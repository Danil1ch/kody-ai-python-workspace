import React from "react";

const PY_KEYWORDS = new Set([
  "False",
  "None",
  "True",
  "and",
  "as",
  "assert",
  "async",
  "await",
  "break",
  "class",
  "continue",
  "def",
  "del",
  "elif",
  "else",
  "except",
  "finally",
  "for",
  "from",
  "global",
  "if",
  "import",
  "in",
  "is",
  "lambda",
  "nonlocal",
  "not",
  "or",
  "pass",
  "raise",
  "return",
  "try",
  "while",
  "with",
  "yield",
]);
const PY_BUILTINS = new Set([
  "print",
  "input",
  "int",
  "str",
  "float",
  "bool",
  "len",
  "range",
  "list",
  "dict",
  "set",
  "tuple",
  "type",
  "abs",
  "round",
  "min",
  "max",
  "sum",
  "sorted",
  "reversed",
  "map",
  "filter",
  "open",
]);

export function tokenizeLine(line) {
  const tokens = [];
  let i = 0;
  const n = line.length;
  while (i < n) {
    const c = line[i];
    if (c === " " || c === "\t") {
      let j = i;
      while (j < n && (line[j] === " " || line[j] === "\t")) j++;
      tokens.push({ type: "ws", text: line.slice(i, j) });
      i = j;
      continue;
    }
    if (c === "#") {
      tokens.push({ type: "comment", text: line.slice(i) });
      break;
    }
    if (c === '"' || c === "'") {
      const quote = c;
      let j = i + 1;
      while (j < n) {
        if (line[j] === "\\" && j + 1 < n) {
          j += 2;
          continue;
        }
        if (line[j] === quote) {
          j++;
          break;
        }
        j++;
      }
      tokens.push({ type: "str", text: line.slice(i, j) });
      i = j;
      continue;
    }
    if (/[0-9]/.test(c)) {
      let j = i;
      while (j < n && /[0-9_.]/.test(line[j])) j++;
      tokens.push({ type: "num", text: line.slice(i, j) });
      i = j;
      continue;
    }
    if (/[A-Za-z_]/.test(c)) {
      let j = i;
      while (j < n && /[A-Za-z0-9_]/.test(line[j])) j++;
      const text = line.slice(i, j);
      let type = "name";
      if (PY_KEYWORDS.has(text)) type = "kw";
      else if (PY_BUILTINS.has(text)) type = "fn";
      tokens.push({ type, text });
      i = j;
      continue;
    }
    if ("+-*/%=<>!&|^~,.:;()[]{}".includes(c)) {
      tokens.push({ type: "op", text: c });
      i++;
      continue;
    }
    tokens.push({ type: "op", text: c });
    i++;
  }
  return tokens;
}

export function renderTokens(line, key) {
  const toks = tokenizeLine(line);
  return toks.map((t, idx) => {
    if (t.type === "ws") return t.text;
    const cls = `tok-${t.type === "comment" ? "comment" : t.type}`;
    return (
      <span key={`${key}-${idx}`} className={cls}>
        {t.text}
      </span>
    );
  });
}
