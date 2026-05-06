function normText(s) {
  return String(s || "").trim();
}

function hasHtmlLike(s) {
  const t = String(s || "");
  return /<\s*script\b|<\s*\/\s*script\s*>|<[^>]+>/.test(t);
}

export const SECTION_KEYS = ["understood", "studying", "confused", "questions"];
export const ACTION_TYPES = ["notes_add_item", "notes_move_item", "notes_update_item"];
export const EDITOR_ACTION_TYPES = ["editor_replace_lines", "editor_insert_after_line"];

const _FORBIDDEN_CODE_RE = /\b(import\s+os|import\s+subprocess|import\s+socket|import\s+requests|import\s+urllib|from\s+urllib|eval\s*\(|exec\s*\(|__import__\s*\(|open\s*\(|pathlib\b)\b/i;

export function parseKodyWorkspaceResponse(raw) {
  const text = String(raw ?? "");
  const fence = text.match(/```(?:json)?\s*([\s\S]*?)```/i);
  const candidate = fence ? fence[1].trim() : text.trim();
  try {
    const obj = JSON.parse(candidate);
    if (obj && typeof obj === "object") {
      return {
        message: String(obj.message ?? "").trim() || text.trim(),
        suggestedActions: Array.isArray(obj.suggestedActions) ? obj.suggestedActions : [],
        hint: obj.hint && typeof obj.hint === "object" ? obj.hint : null,
        ok: true,
      };
    }
  } catch (_) {
    // ignore
  }
  return { message: text.trim(), suggestedActions: [], hint: null, ok: false };
}

export function validateSuggestedActions(actions, learningMap) {
  const map = learningMap && typeof learningMap === "object" ? learningMap : {};
  const itemsBySection = Object.fromEntries(
    SECTION_KEYS.map((k) => [k, Array.isArray(map[k]) ? map[k] : []]),
  );
  const idSet = new Set();
  for (const k of SECTION_KEYS) {
    for (const it of itemsBySection[k]) {
      if (it && typeof it === "object" && it.id) idSet.add(String(it.id));
    }
  }

  const dedup = new Set();
  const out = [];
  const list = Array.isArray(actions) ? actions : [];

  for (const a of list) {
    if (!a || typeof a !== "object") continue;
    const type = normText(a.type);
    if (!ACTION_TYPES.includes(type)) continue;

    if (type === "notes_add_item") {
      const section = normText(a.section);
      const text = normText(a.text);
      if (!SECTION_KEYS.includes(section)) continue;
      if (!text || text.length > 80) continue;
      if (hasHtmlLike(text)) continue;
      const key = `${section}:${text.toLowerCase()}`;
      if (dedup.has(key)) continue;
      // avoid duplicates already present
      const exists = (itemsBySection[section] || []).some(
        (it) => String(it?.text || "").trim().toLowerCase() === text.toLowerCase(),
      );
      if (exists) continue;
      dedup.add(key);
      out.push({ type, section, text });
    }

    if (type === "notes_move_item") {
      const itemId = normText(a.itemId);
      const from = normText(a.from);
      const to = normText(a.to);
      if (!itemId || !idSet.has(itemId)) continue;
      if (!SECTION_KEYS.includes(from) || !SECTION_KEYS.includes(to)) continue;
      if (from === to) continue;
      out.push({ type, itemId, from, to });
    }

    if (type === "notes_update_item") {
      const itemId = normText(a.itemId);
      const text = normText(a.text);
      if (!itemId || !idSet.has(itemId)) continue;
      if (!text || text.length > 80) continue;
      if (hasHtmlLike(text)) continue;
      out.push({ type, itemId, text });
    }

    if (out.length >= 3) break;
  }

  return out;
}

export function applySuggestedActions(actions, learningMap, makeId) {
  const mkId =
    typeof makeId === "function"
      ? makeId
      : () => `n${Date.now()}_${Math.random().toString(16).slice(2)}`;
  const map = learningMap && typeof learningMap === "object" ? learningMap : {};
  const next = {
    understood: Array.isArray(map.understood) ? [...map.understood] : [],
    studying: Array.isArray(map.studying) ? [...map.studying] : [],
    confused: Array.isArray(map.confused) ? [...map.confused] : [],
    questions: Array.isArray(map.questions) ? [...map.questions] : [],
  };

  const findItem = (id) => {
    for (const k of SECTION_KEYS) {
      const idx = next[k].findIndex((it) => String(it?.id || "") === id);
      if (idx >= 0) return { section: k, idx, item: next[k][idx] };
    }
    return null;
  };

  for (const a of actions) {
    if (a.type === "notes_add_item") {
      next[a.section] = [{ id: mkId(), text: a.text }, ...next[a.section]].slice(0, 80);
    }
    if (a.type === "notes_move_item") {
      const found = findItem(a.itemId);
      if (!found) continue;
      const [it] = next[found.section].splice(found.idx, 1);
      next[a.to] = [it, ...next[a.to]].slice(0, 80);
    }
    if (a.type === "notes_update_item") {
      const found = findItem(a.itemId);
      if (!found) continue;
      next[found.section][found.idx] = { ...found.item, text: a.text };
    }
  }

  return next;
}

function toInt(v) {
  const n = Number(v);
  if (!Number.isFinite(n)) return null;
  const i = Math.trunc(n);
  return i === n ? i : null;
}

export function validateEditorActions(actions, sourceText) {
  const src = String(sourceText ?? "");
  const lines = src.split("\n");
  const maxLine = Math.max(1, lines.length);

  const out = [];
  const list = Array.isArray(actions) ? actions : [];

  for (const a of list) {
    if (!a || typeof a !== "object") continue;
    const type = normText(a.type);
    if (!EDITOR_ACTION_TYPES.includes(type)) continue;

    if (type === "editor_replace_lines") {
      const startLine = toInt(a.startLine);
      const endLine = toInt(a.endLine);
      const newText = String(a.newText ?? "");
      if (!startLine || !endLine) continue;
      if (startLine < 1 || endLine < 1 || startLine > endLine) continue;
      if (startLine > maxLine || endLine > maxLine) continue;
      if (newText.length > 800) continue;
      if (_FORBIDDEN_CODE_RE.test(newText)) continue;
      out.push({ type, startLine, endLine, newText });
    }

    if (type === "editor_insert_after_line") {
      const line = toInt(a.line);
      const newText = String(a.newText ?? "");
      if (!line) continue;
      if (line < 0 || line > maxLine) continue; // 0 == insert at top
      if (newText.length > 800) continue;
      if (_FORBIDDEN_CODE_RE.test(newText)) continue;
      out.push({ type, line, newText });
    }

    if (out.length >= 3) break;
  }
  return out;
}

export function applyEditorActions(actions, sourceText) {
  const src = String(sourceText ?? "");
  const lines = src.split("\n");
  const maxLine = Math.max(1, lines.length);
  let outLines = [...lines];

  const list = Array.isArray(actions) ? actions : [];
  for (const a of list) {
    if (!a || typeof a !== "object") continue;
    if (a.type === "editor_replace_lines") {
      const startLine = toInt(a.startLine);
      const endLine = toInt(a.endLine);
      if (!startLine || !endLine) continue;
      if (startLine < 1 || endLine < 1 || startLine > endLine) continue;
      if (startLine > maxLine || endLine > maxLine) continue;
      const newText = String(a.newText ?? "");
      const newLines = newText.replace(/\r\n/g, "\n").split("\n");
      outLines.splice(startLine - 1, endLine - startLine + 1, ...newLines);
    }
    if (a.type === "editor_insert_after_line") {
      const line = toInt(a.line);
      if (line === null) continue;
      if (line < 0 || line > maxLine) continue;
      const newText = String(a.newText ?? "");
      const newLines = newText.replace(/\r\n/g, "\n").split("\n");
      outLines.splice(line, 0, ...newLines);
    }
  }

  return outLines.join("\n");
}

export function validateWorkspaceActions(actions, learningMap, sourceText) {
  const list = Array.isArray(actions) ? actions : [];
  const notesActions = validateSuggestedActions(list, learningMap);
  const editorActions = validateEditorActions(list, sourceText);
  // cap total across both
  const total = [...notesActions, ...editorActions].slice(0, 3);
  return {
    notesActions: total.filter((a) => ACTION_TYPES.includes(a.type)),
    editorActions: total.filter((a) => EDITOR_ACTION_TYPES.includes(a.type)),
  };
}

