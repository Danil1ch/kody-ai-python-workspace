import React from "react";
import { Icon } from "./icons.jsx";
import { T } from "./i18n.js";

function mentorActionLabel(action) {
  const key = `mentor_kind_${String(action || "").trim()}`;
  const v = T(key);
  if (v == null || v === key) return action || "kody";
  return v;
}

export function MentorPanel({
  messages,
  loading,
  error,
  dockDraft,
  onDockDraftChange,
  onDockSend,
  onQuickHint,
  onQuickExplainError,
  onQuickWhatNext,
  canExplainError,
  mentorBusy,
  aiAvailable,
  dockLessonKey = "",
  dockPlaceholder = "",
  followupHint = "",
  /** "dock" legacy full-width bar; "side" right column under CodeLab */
  variant = "dock",
}) {
  const isSide = variant === "side";
  const messagesScrollRef = React.useRef(null);
  const dockInputRef = React.useRef(null);

  React.useLayoutEffect(() => {
    const ta = dockInputRef.current;
    if (!ta) return;
    const min = isSide ? 60 : 72;
    const max = isSide ? 120 : 140;
    ta.style.height = `${min}px`;
    const next = Math.min(max, Math.max(min, ta.scrollHeight));
    ta.style.height = `${next}px`;
  }, [dockDraft, isSide]);

  React.useEffect(() => {
    const el = messagesScrollRef.current;
    if (!el) return;
    const id = requestAnimationFrame(() => {
      el.scrollTop = el.scrollHeight;
    });
    return () => cancelAnimationFrame(id);
  }, [messages.length, loading, error, dockLessonKey]);

  const onKeyDown = (e) => {
    if (e.key !== "Enter") return;
    if (e.shiftKey) return;
    e.preventDefault();
    if (mentorBusy || !aiAvailable || !String(dockDraft || "").trim()) return;
    onDockSend?.();
  };

  const quickButtons = (
    <>
      <button
        type="button"
        className={`btn btn-sm mentor-dock-quick-btn${isSide ? " mentor-dock-quick-btn--side" : ""}`}
        disabled={!!mentorBusy || !aiAvailable}
        onClick={() => onQuickHint?.()}
      >
        <Icon name="lightbulb" size={11} /> {T("predict_btn_hint")}
      </button>
      <button
        type="button"
        className={`btn btn-sm mentor-dock-quick-btn${isSide ? " mentor-dock-quick-btn--side" : ""}`}
        disabled={!!mentorBusy || !aiAvailable || !canExplainError}
        onClick={() => onQuickExplainError?.()}
      >
        <Icon name="terminal" size={11} /> {T("mentor_btn_explain_error")}
      </button>
      <button
        type="button"
        className={`btn btn-sm mentor-dock-quick-btn${isSide ? " mentor-dock-quick-btn--side" : ""}`}
        disabled={!!mentorBusy || !aiAvailable}
        onClick={() => onQuickWhatNext?.()}
      >
        <Icon name="chevron-right" size={11} /> {T("kody_dock_what_next")}
      </button>
    </>
  );

  return (
    <section
      className={[
        "mentor-dock-root",
        "mentor-panel",
        "mentor-dock",
        isSide ? "mentor-dock-root--side" : "card",
      ]
        .filter(Boolean)
        .join(" ")}
      data-block="mentor-dock"
      data-mentor-variant={variant}
    >
      <header className={`mentor-dock-header${isSide ? " mentor-dock-header--side" : ""}`}>
        <div className={`mentor-dock-header-row${isSide ? " mentor-dock-header-row--side" : ""}`}>
          <span className="mentor-dock-header-icon">
            <Icon name="sparkles" size={11} />
          </span>
          <span className="mentor-dock-header-title">
            {isSide ? T("kody_side_header") : "Kody"}
          </span>
        </div>
        {!isSide ? <p className="mentor-dock-sub">{T("kody_dock_subtitle")}</p> : null}
      </header>

      <div
        ref={messagesScrollRef}
        className={`mentor-dock-messages${isSide ? " mentor-dock-messages--side" : ""}`}
      >
        {error ? (
          <div className="mentor-card mentor-card--err" role="alert">
            {error}
          </div>
        ) : null}

        {messages.length === 0 && !loading && !error ? (
          <p className={`mentor-empty${isSide ? " mentor-empty--side" : ""}`}>
            {isSide ? T("kody_side_empty") : T("mentor_panel_empty")}
          </p>
        ) : null}

        <div className="mentor-dock-feed-inner">
          {messages.map((m) => {
            const isUser = m.role === "user";
            const isSys = m.role === "system";
            return (
              <div
                key={m.id}
                className={`mentor-bubble ${isUser ? "mentor-bubble--user" : isSys ? "mentor-bubble--sys" : "mentor-bubble--assistant"}`}
              >
                <div className="mentor-bubble-meta">
                  {isUser
                    ? T("kody_dock_role_user")
                    : isSys
                      ? T("kody_dock_role_system")
                      : mentorActionLabel(m.action || m.kind)}
                </div>
                {m.text ? (
                  <div className="mentor-bubble-text" style={{ whiteSpace: "pre-wrap" }}>
                    {m.text}
                  </div>
                ) : null}
                {m.explanationStatus === "passed" ? (
                  <div className="mentor-bubble-status ok">{T("explanation_status_passed")}</div>
                ) : null}
                {m.explanationStatus === "partial" ? (
                  <div className="mentor-bubble-status warn">{T("explanation_status_partial")}</div>
                ) : null}
                {m.explanationStatus === "failed" ? (
                  <div className="mentor-bubble-status err">{T("explanation_status_failed")}</div>
                ) : null}
                {m.suggestedLine != null && m.suggestedLine > 0 ? (
                  <div className="mentor-bubble-line">{T("mentor_line_hint", m.suggestedLine)}</div>
                ) : null}
              </div>
            );
          })}
          {loading ? (
            <div
              className="mentor-bubble mentor-bubble--assistant mentor-bubble--pending"
              aria-live="polite"
              aria-busy="true"
            >
              <div className="mentor-bubble-text mentor-bubble-text--thinking">
                {T("mentor_panel_thinking")}
              </div>
            </div>
          ) : null}
        </div>
      </div>

      <footer className={`mentor-dock-footer${isSide ? " mentor-dock-footer--side" : ""}`}>
        <div className={`mentor-dock-quick${isSide ? " mentor-dock-quick--side" : ""}`}>{quickButtons}</div>

        {isSide && String(followupHint || "").trim() ? (
          <div className="mentor-followup-hint muted">{followupHint}</div>
        ) : null}

        {isSide ? (
          <div className="mentor-side-composer">
            <textarea
              ref={dockInputRef}
              className="mentor-side-input"
              rows={2}
              value={dockDraft}
              onChange={(e) => onDockDraftChange?.(e.target.value)}
              onKeyDown={onKeyDown}
              placeholder={String(dockPlaceholder || "").trim() || T("kody_dock_placeholder")}
              disabled={!!mentorBusy || !aiAvailable}
              title={T("kody_dock_enter_hint")}
            />
            <button
              type="button"
              className="mentor-side-send"
              aria-label={T("kody_dock_send")}
              title={T("kody_dock_send")}
              disabled={!!mentorBusy || !aiAvailable || !String(dockDraft || "").trim()}
              onClick={() => onDockSend?.()}
            >
              <Icon name="send" size={15} />
            </button>
          </div>
        ) : (
          <div className="mentor-dock-compose">
            <textarea
              ref={dockInputRef}
              className="input mentor-dock-input mentor-input"
              rows={2}
              value={dockDraft}
              onChange={(e) => onDockDraftChange?.(e.target.value)}
              onKeyDown={onKeyDown}
              placeholder={String(dockPlaceholder || "").trim() || T("kody_dock_placeholder")}
              disabled={!!mentorBusy || !aiAvailable}
              title={T("kody_dock_enter_hint")}
            />
            <button
              type="button"
              className="btn btn-sm btn-primary mentor-dock-send-btn"
              disabled={!!mentorBusy || !aiAvailable || !String(dockDraft || "").trim()}
              onClick={() => onDockSend?.()}
            >
              {T("kody_dock_send")}
            </button>
            <div className="mentor-dock-compose-actions">
              <span className="mentor-dock-hint muted">{T("kody_dock_enter_hint")}</span>
            </div>
          </div>
        )}
      </footer>
    </section>
  );
}
