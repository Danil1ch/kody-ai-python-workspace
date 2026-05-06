import React from "react";
import { Icon } from "./icons.jsx";
import { T } from "./i18n.js";

function makeId() {
  return `n${Date.now()}_${Math.random().toString(16).slice(2)}`;
}

function normalizeItems(items) {
  if (!Array.isArray(items)) return [];
  return items
    .map((x) => {
      if (typeof x === "string") return { id: makeId(), text: x };
      const id = String(x?.id || "").trim();
      const text = String(x?.text || "").trim();
      if (!text) return null;
      return { id: id || makeId(), text };
    })
    .filter(Boolean);
}

export function normalizeLearningMap(raw) {
  const blank = { understood: [], studying: [], confused: [], questions: [] };
  const obj = raw && typeof raw === "object" ? raw : {};
  return {
    understood: normalizeItems(obj.understood ?? obj.understoodItems),
    studying: normalizeItems(obj.studying ?? obj.learning ?? obj.studyingItems),
    confused: normalizeItems(obj.confused ?? obj.unclear ?? obj.confusedItems),
    questions: normalizeItems(obj.questions ?? obj.questionsItems),
  };
}

const SECTIONS = [
  { key: "understood", titleKey: "ws_section_understood", accentClass: "section-understood" },
  { key: "studying", titleKey: "ws_section_studying", accentClass: "section-studying" },
  { key: "confused", titleKey: "ws_section_confused", accentClass: "section-confused" },
  { key: "questions", titleKey: "ws_section_questions", accentClass: "section-questions" },
];

export function NotesPanel({
  displayName = "Студент",
  streakDays = 0,
  onOpenProfile,
  onOpenSettings,
  learningMap,
  onLearningMapChange,
}) {
  const notes = React.useMemo(() => normalizeLearningMap(learningMap), [learningMap]);

  const [draft, setDraft] = React.useState("");
  const [activeKey, setActiveKey] = React.useState("studying");
  const inputRef = React.useRef(null);

  const addTo = React.useCallback(
    (key, text) => {
      const t = String(text || "").trim();
      if (!t) return;
      const k = String(key || "studying");
      onLearningMapChange?.({
        ...notes,
        [k]: [{ id: makeId(), text: t }, ...(notes[k] || [])].slice(0, 80),
      });
    },
    [notes, onLearningMapChange],
  );

  const removeAt = React.useCallback(
    (key, idx) => {
      const k = String(key || "");
      onLearningMapChange?.({
        ...notes,
        [k]: (notes[k] || []).filter((_, i) => i !== idx),
      });
    },
    [notes, onLearningMapChange],
  );

  const doAdd = React.useCallback(() => {
    const v = String(draft || "").trim();
    if (!v) return;
    addTo(activeKey, v);
    setDraft("");
    requestAnimationFrame(() => inputRef.current?.focus?.());
  }, [draft, activeKey, addTo]);

  return (
    <div className="learning-map-panel" data-component="LearningMapPanel">
      <header className="learning-map-header">
        <div className="learning-map-title-row">
          <div className="learning-map-title">{T("learning_map_title")}</div>
        </div>
        <div className="learning-map-meta">{T("learning_map_meta")}</div>
      </header>

      <div className="learning-map-quick-add">
        <div className="learning-map-input-row">
          <input
            ref={inputRef}
            className="learning-map-input"
            type="text"
            placeholder={T("learning_map_add_placeholder")}
            value={draft}
            onChange={(e) => setDraft(e.target.value)}
            onKeyDown={(e) => {
              if (e.key !== "Enter") return;
              e.preventDefault();
              doAdd();
            }}
          />
          <button
            className="learning-map-add-btn"
            type="button"
            onClick={doAdd}
            disabled={!String(draft || "").trim()}
          >
            {T("learning_map_add_btn")}
          </button>
        </div>

        <div className="learning-map-segmented" role="tablist" aria-label={T("learning_map_section_picker")}>
          {SECTIONS.map((s) => (
            <button
              key={s.key}
              type="button"
              className={`learning-map-segment${activeKey === s.key ? " is-active" : ""}`}
              onClick={() => setActiveKey(s.key)}
            >
              {T(s.titleKey)}
            </button>
          ))}
        </div>
      </div>

      <div className="learning-map-sections">
        {SECTIONS.map((s, i) => {
          const items = notes[s.key] || [];
          const showEmpty =
            s.key === "questions" && items.length === 0;
          return (
            <React.Fragment key={s.key}>
              <section className={`learning-map-section ${s.accentClass}`}>
                <div className="learning-map-section-header">
                  <div className="learning-map-section-title">
                    <span className="learning-map-section-dot" aria-hidden="true"></span>
                    <span>{T(s.titleKey)}</span>
                  </div>
                  <span className="learning-map-section-count">{items.length}</span>
                </div>

                <div className="learning-map-items">
                  {items.map((it, idx) => (
                    <div key={it.id || `${idx}`} className="learning-map-item">
                      <div className="learning-map-item-text">{it.text}</div>
                      <button
                        className="learning-map-item-remove"
                        type="button"
                        aria-label={T("delete")}
                        title={T("delete")}
                        onClick={() => removeAt(s.key, idx)}
                      >
                        <svg
                          viewBox="0 0 24 24"
                          width="14"
                          height="14"
                          aria-hidden="true"
                          focusable="false"
                          className="learning-map-trash"
                        >
                          <path
                            fill="currentColor"
                            d="M9 3h6l1 2h4v2H4V5h4l1-2zm1 7h2v8h-2v-8zm4 0h2v8h-2v-8zM7 10h2v8H7v-8zm1-1h8l-1 12H9L8 9z"
                          />
                        </svg>
                      </button>
                    </div>
                  ))}
                </div>

                {showEmpty ? (
                  <div className="learning-map-empty-soft">
                    {T("learning_map_questions_empty")}
                  </div>
                ) : null}
              </section>
              {i < SECTIONS.length - 1 ? <div className="learning-map-divider" /> : null}
            </React.Fragment>
          );
        })}
      </div>
    </div>
  );
}

