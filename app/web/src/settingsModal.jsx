import React from "react";
import { CustomSelect } from "./customSelect.jsx";
import { T } from "./i18n.js";

const APP_VER = "0.2";
const CUSTOM_MODEL = "__custom__";

function catalogEntry(catalog, providerId) {
  const id = String(providerId || "").toLowerCase();
  return catalog.find((p) => p.id === id) ?? null;
}

/** Локальная подсказка по префиксу (как infer_provider_from_key в Python). */
function detectProviderFromKey(key) {
  const k = String(key || "").trim();
  if (!k) return null;
  if (k.startsWith("sk-or-v1-")) return "openrouter";
  if (k.startsWith("AIza")) return "google";
  if (k.startsWith("sk-ant-")) return "anthropic";
  if (k.startsWith("gsk_")) return "groq";
  if (k.startsWith("xai-")) return "xai";
  if (k.startsWith("sk-")) return "openai";
  return "openai";
}

export function SettingsModal({
  open,
  onClose,
  canClose,
  bridgeConnected,
  settings,
  onSaveSettings,
  settingsDraft,
  onSettingsDraftChange,
  providerCatalog = [],
  aiDraft,
  onAiDraftChange,
  aiDirty,
  onSaveAiConnection,
  onClearApiKey,
  aiSaveBusy,
  onResetLesson,
  onResetAll,
  resetLessonBusy,
  resetAllBusy,
  settingsMsg,
  currentLessonLabel,
}) {
  const backdropRef = React.useRef(null);
  const [confirmLesson, setConfirmLesson] = React.useState(false);
  const [confirmAll, setConfirmAll] = React.useState(false);
  const [confirmClearKey, setConfirmClearKey] = React.useState(false);
  const [showApiKey, setShowApiKey] = React.useState(false);

  React.useEffect(() => {
    if (!open) {
      setConfirmLesson(false);
      setConfirmAll(false);
      setConfirmClearKey(false);
      setShowApiKey(false);
    }
  }, [open]);

  React.useEffect(() => {
    if (!open) return undefined;
    const onKey = (e) => {
      if (e.key === "Escape" && canClose && !confirmLesson && !confirmAll && !confirmClearKey)
        onClose();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [open, canClose, onClose, confirmLesson, confirmAll, confirmClearKey]);

  if (!open) return null;

  const hk = !!settings?.hasApiKey;
  const lang = settingsDraft.language === "en" ? "en" : "ru";
  const catalog = Array.isArray(providerCatalog) ? providerCatalog : [];
  const prov = String(aiDraft.provider || "openrouter").toLowerCase();
  const isOllama = prov === "ollama";
  const provEntry = catalogEntry(catalog, prov);
  const modelList = provEntry?.models ?? [];
  const keyPh = provEntry?.keyPlaceholder ?? T("settings_api_key_label");
  const defaultModel = provEntry?.defaultModel ?? modelList[0] ?? "";

  const providerOptions =
    catalog.length > 0
      ? catalog.map((p) => ({ value: p.id, label: p.label }))
      : [{ value: prov, label: prov }];
  if (catalog.length && !providerOptions.some((o) => o.value === prov)) {
    providerOptions.unshift({ value: prov, label: prov });
  }

  const modelOptions = modelList.map((m) => ({ value: m, label: m }));
  if (modelList.length) {
    modelOptions.push({ value: CUSTOM_MODEL, label: "Своя модель" });
  }

  let modelSelectValue = CUSTOM_MODEL;
  if (modelList.length) {
    if (!aiDraft.modelIsCustom && modelList.includes(aiDraft.model)) {
      modelSelectValue = aiDraft.model;
    } else {
      modelSelectValue = CUSTOM_MODEL;
    }
  }

  const detected = detectProviderFromKey(aiDraft.apiKeyLocal);
  const detectedLabel =
    catalogEntry(catalog, detected)?.label || detected || "";

  const onProviderPick = (v) => {
    const pid = String(v || "").toLowerCase();
    onAiDraftChange((a) => {
      const e = catalogEntry(catalog, pid);
      const models = e?.models ?? [];
      const dm = (e?.defaultModel || models[0] || "").trim();
      let newModel = String(a.model || "");
      let modelIsCustom = !!a.modelIsCustom;
      if (pid === "ollama") {
        newModel = dm || newModel || "llama3";
        modelIsCustom = !!(newModel && !models.includes(newModel));
      } else if (models.length) {
        if (!models.includes(newModel)) {
          newModel = dm;
          modelIsCustom = false;
        } else {
          modelIsCustom = false;
        }
      } else {
        modelIsCustom = true;
      }
      return {
        ...a,
        provider: pid,
        apiKeyLocal: pid === "ollama" ? "" : a.apiKeyLocal,
        model: newModel,
        modelIsCustom,
      };
    });
  };

  const onModelPick = (v) => {
    if (v === CUSTOM_MODEL) {
      onAiDraftChange((a) => ({
        ...a,
        modelIsCustom: true,
        model: String(a.model || ""),
      }));
      return;
    }
    onAiDraftChange((a) => ({
      ...a,
      modelIsCustom: false,
      model: String(v),
    }));
  };

  const showModelDropdown = catalog.length > 0 && modelList.length > 0;
  const showCustomModelField =
    aiDraft.modelIsCustom || !showModelDropdown;

  return (
    <div
      className="modal-overlay"
      ref={backdropRef}
      role="presentation"
      onMouseDown={(e) => {
        if (
          e.target === backdropRef.current &&
          canClose &&
          !confirmLesson &&
          !confirmAll &&
          !confirmClearKey
        )
          onClose();
      }}
    >
      <div className="kody-settings-modal" role="dialog" aria-modal="true" aria-labelledby="settings-modal-title" onMouseDown={(e) => e.stopPropagation()}>
        <header className="kody-settings-header">
          <div>
            <h2 className="kody-settings-title" id="settings-modal-title">
              {T("settings_title")}
            </h2>
            <div className="kody-settings-subtitle">{T("settings_subtitle")}</div>
          </div>
          <button
            className="kody-settings-close"
            type="button"
            aria-label={T("close")}
            onClick={() => canClose && !confirmLesson && !confirmAll && !confirmClearKey && onClose()}
            disabled={!canClose || confirmLesson || confirmAll || confirmClearKey}
          >
            ×
          </button>
        </header>

        {settingsMsg?.type === "error" && (
          <div className="kody-modal-status kody-modal-status--error">{settingsMsg.message}</div>
        )}

        <main className="kody-settings-body">
          <section className="kody-settings-section" data-section="ai-connection">
            <div className="kody-settings-section-title">{T("settings_section_ai")}</div>
            <div className="kody-settings-grid">
              <label className="kody-settings-field">
                <span className="kody-settings-label">{T("settings_provider")}</span>
                <CustomSelect
                  value={prov}
                  options={providerOptions}
                  onChange={onProviderPick}
                  disabled={!bridgeConnected || aiSaveBusy}
                  placeholder={T("settings_provider")}
                  ariaLabel={T("settings_provider")}
                  className="kody-settings-select"
                />
              </label>

              <div className="kody-settings-help">
                {T("settings_provider_help")}
              </div>

              <div className="kody-settings-field">
                <span className="kody-settings-label">{T("settings_model")}</span>
                {showModelDropdown ? (
                  <CustomSelect
                    value={modelSelectValue}
                    options={modelOptions}
                    onChange={onModelPick}
                    disabled={!bridgeConnected || aiSaveBusy}
                    placeholder={T("settings_model")}
                    ariaLabel={T("settings_model")}
                    className="kody-settings-select"
                  />
                ) : null}
                {showCustomModelField ? (
                  <input
                    className="kody-settings-input"
                    value={aiDraft.model}
                    disabled={!bridgeConnected || aiSaveBusy}
                    placeholder={defaultModel || "model-id"}
                    onChange={(e) =>
                      onAiDraftChange((a) => ({
                        ...a,
                        model: e.target.value,
                        modelIsCustom: true,
                      }))
                    }
                  />
                ) : null}
              </div>

              {isOllama ? (
                <div className="kody-settings-help">{T("settings_ollama_keyless")}</div>
              ) : (
                <label className="kody-settings-field">
                  <span className="kody-settings-label">{T("settings_api_key_label")}</span>
                  <div className="kody-settings-input-row">
                    <input
                      className="kody-settings-input"
                      type={showApiKey ? "text" : "password"}
                      autoComplete="off"
                      spellCheck={false}
                      value={aiDraft.apiKeyLocal}
                      disabled={!bridgeConnected || aiSaveBusy}
                      placeholder={
                        hk && settings?.maskedApiKey
                          ? `${T("settings_api_key_saved")}: ${String(settings.maskedApiKey)}`
                          : keyPh
                      }
                      onChange={(e) => onAiDraftChange((a) => ({ ...a, apiKeyLocal: e.target.value }))}
                    />
                    <button
                      className="kody-settings-small-btn"
                      type="button"
                      disabled={!bridgeConnected || aiSaveBusy}
                      onClick={() => setShowApiKey((v) => !v)}
                    >
                      {showApiKey ? T("hide") : T("show")}
                    </button>
                  </div>
                </label>
              )}

              {detected && (aiDraft.apiKeyLocal || "").trim() ? (
                <div className="kody-settings-help">
                  По префиксу похоже на: {detectedLabel}. После сохранения запишется соответствующий провайдер.
                </div>
              ) : null}

              <div className="kody-settings-help">
                {T("settings_api_key_help")}
              </div>

              <div className="kody-settings-status-row">
                <span>{T("settings_key_status")}</span>
                <div className="kody-settings-status-group">
                  {hk ? (
                    <>
                      <span className="kody-settings-chip kody-settings-chip-success">
                        <span className="kody-settings-chip-dot" />
                        {T("settings_key_added")}
                      </span>
                      <span>{String(settings?.maskedApiKey || "")}</span>
                    </>
                  ) : (
                    <span className="kody-settings-chip">{T("settings_key_missing")}</span>
                  )}
                </div>
              </div>

              <div className="kody-settings-input-row">
                <button
                  className="kody-settings-btn kody-settings-btn-primary"
                  type="button"
                  disabled={!bridgeConnected || aiSaveBusy}
                  onClick={() => void onSaveAiConnection()}
                >
                  {T("settings_save_ai")}
                </button>
              </div>

              {!isOllama && hk ? (
                <div className="kody-settings-danger-zone">
                  {!confirmClearKey ? (
                    <button
                      className="kody-settings-danger-btn"
                      type="button"
                      disabled={!bridgeConnected || aiSaveBusy}
                      onClick={() => setConfirmClearKey(true)}
                    >
                      {T("settings_delete_key")}
                    </button>
                  ) : (
                    <div className="kody-settings-help">
                      <div style={{ marginBottom: 10 }}>
                        {T("settings_delete_key_confirm")}
                      </div>
                      <div className="kody-settings-input-row">
                        <button
                          className="kody-settings-btn kody-settings-btn-primary"
                          type="button"
                          disabled={aiSaveBusy}
                          onClick={async () => {
                            await onClearApiKey();
                            setConfirmClearKey(false);
                          }}
                        >
                          {T("settings_delete_key_apply")}
                        </button>
                        <button className="kody-settings-btn" type="button" onClick={() => setConfirmClearKey(false)}>
                          {T("cancel")}
                        </button>
                      </div>
                    </div>
                  )}
                </div>
              ) : null}

              {!bridgeConnected ? (
                <div className="kody-settings-help">
                  {T("settings_bridge_offline")}
                </div>
              ) : null}
            </div>
          </section>

          <section className="kody-settings-section" data-section="language">
            <div className="kody-settings-section-title">{T("settings_section_language")}</div>
            <div className="kody-settings-language-row">
              <div>
                <div className="kody-settings-row-title">{T("settings_language_title")}</div>
                <div className="kody-settings-row-subtitle">{T("settings_language_subtitle")}</div>
              </div>
              <div className="kody-settings-segmented" role="tablist" aria-label={T("settings_section_language")}>
                <button
                  className={`kody-settings-segment${lang === "ru" ? " is-active" : ""}`}
                  type="button"
                  onClick={async () => {
                    onSettingsDraftChange((s) => ({ ...s, language: "ru" }));
                    await onSaveSettings({ language: "ru" });
                  }}
                >
                  RU
                </button>
                <button
                  className={`kody-settings-segment${lang === "en" ? " is-active" : ""}`}
                  type="button"
                  onClick={async () => {
                    onSettingsDraftChange((s) => ({ ...s, language: "en" }));
                    await onSaveSettings({ language: "en" });
                  }}
                >
                  EN
                </button>
              </div>
            </div>
          </section>

          <section className="kody-settings-section" data-section="about">
            <div className="kody-settings-section-title">{T("settings_section_about")}</div>
            <div className="kody-settings-about-list">
              <div className="kody-settings-about-row">
                <span>{T("settings_about_version")}</span>
                <span className="kody-settings-about-value">Kody web-shell v{APP_VER}</span>
              </div>
              <div className="kody-settings-about-row">
                <span>Bridge</span>
                <span className="kody-settings-about-value">{bridgeConnected ? "connected" : "offline"}</span>
              </div>
            </div>
          </section>
        </main>

        <footer className="kody-settings-footer">
          <button className="kody-settings-btn kody-settings-btn-primary" type="button" disabled={!bridgeConnected} onClick={() => onSaveSettings()}>
            {T("settings_save_interface")}
          </button>
          <button className="kody-settings-btn" type="button" disabled={!canClose || confirmLesson || confirmAll || confirmClearKey} onClick={onClose}>
            {T("close")}
          </button>
        </footer>
      </div>
    </div>
  );
}
