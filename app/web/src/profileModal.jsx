import React from "react";
import { T } from "./i18n.js";

export function ProfileModal({
  open,
  onClose,
  canClose,
  draft,
  onDraftChange,
  onSaveProfile,
  saveStatus,
  learningProgress,
  streakDays,
  streakHintEmpty,
  bridgeConnected = false,
}) {
  const backdropRef = React.useRef(null);

  React.useEffect(() => {
    if (!open) return undefined;
    const onKey = (e) => {
      if (e.key === "Escape" && canClose) onClose();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [open, canClose, onClose]);

  if (!open) return null;

  const av = (draft.name || "С").slice(0, 1).toUpperCase();

  return (
    <div
      className="modal-overlay"
      ref={backdropRef}
      role="presentation"
      onMouseDown={(e) => {
        if (e.target === backdropRef.current && canClose) onClose();
      }}
    >
      <div className="kody-profile-modal" role="dialog" aria-modal="true" aria-labelledby="profile-modal-title" onMouseDown={(e) => e.stopPropagation()}>
        <header className="kody-profile-header">
          <div className="kody-profile-avatar" aria-hidden="true">
            {av}
          </div>
          <div className="kody-profile-title-group">
            <h2 className="kody-profile-name" id="profile-modal-title">
              {draft.name || "Студент"}
            </h2>
            <div className="kody-profile-subtitle">{T("profile_subtitle")}</div>
          </div>
          <div className="kody-profile-badge">
            {bridgeConnected ? T("profile_badge_local") : T("profile_badge_offline")}
          </div>
          <button
            className="kody-profile-close"
            type="button"
            aria-label={T("close")}
            onClick={() => canClose && onClose()}
            disabled={!canClose}
          >
            ×
          </button>
        </header>

        {saveStatus?.type === "error" && (
          <div className="kody-modal-status kody-modal-status--error">
            {saveStatus.message ?? saveStatus.text ?? "Ошибка сохранения."}
          </div>
        )}
        {saveStatus?.type === "ok" && (
          <div className="kody-modal-status kody-modal-status--ok">
            {saveStatus.message ?? saveStatus.text ?? "Сохранено."}
          </div>
        )}

        <main className="kody-profile-body">
          <section className="kody-profile-section" data-section="main">
            <div className="kody-profile-section-title">{T("profile_section_main")}</div>
            <label className="kody-profile-field">
              <span className="kody-profile-label">{T("profile_name_label")}</span>
              <input
                className="kody-profile-input"
                type="text"
                name="profileName"
                placeholder={T("profile_name_placeholder")}
                autoComplete="nickname"
                value={draft.name}
                onChange={(e) => onDraftChange((s) => ({ ...s, name: e.target.value }))}
              />
            </label>
          </section>

          <section className="kody-profile-section" data-section="streak">
            <div className="kody-profile-section-title">{T("profile_section_streak")}</div>
            <div className="kody-profile-streak-card">
              <div className="kody-profile-flame" aria-hidden="true">
                🔥
              </div>
              <div>
                {streakDays > 0 ? (
                  <>
                    <div className="kody-profile-streak-main">
                      <span className="kody-profile-streak-value">{streakDays}</span>
                      <span className="kody-profile-streak-label">{T("profile_streak_label")}</span>
                    </div>
                    <div className="kody-profile-streak-hint">{T("profile_streak_hint")}</div>
                  </>
                ) : (
                  <div className="kody-profile-streak-hint">{streakHintEmpty}</div>
                )}
              </div>
            </div>
          </section>
        </main>

        <footer className="kody-profile-footer">
          <button className="kody-profile-btn kody-profile-btn-primary" type="button" onClick={onSaveProfile}>
            {T("save")}
          </button>
          <button className="kody-profile-btn" type="button" onClick={onClose} disabled={!canClose}>
            {T("close")}
          </button>
        </footer>
      </div>
    </div>
  );
}
