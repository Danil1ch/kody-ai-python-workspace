import React from "react";
import { runPython } from "./pyrun.js";
import { NotesPanel, normalizeLearningMap } from "./notesPanel.jsx";
import {
  applySuggestedActions,
  applyEditorActions,
  parseKodyWorkspaceResponse,
  validateWorkspaceActions,
} from "./workspace/agentActions.js";
import { ProfileModal } from "./profileModal.jsx";
import { SettingsModal } from "./settingsModal.jsx";
import {
  initKodyBridge,
  getInitialState,
  updateStreakOnActivity,
  getProfile,
  saveProfile,
  getSettings,
  saveSettings,
  saveAiConnection,
  clearApiKey,
  getProviderCatalog,
  resetAllWebProgress,
  loadWorkspaceState,
  saveWorkspaceState,
  clearWorkspaceState,
  loadLearningMap,
  saveLearningMap,
  loadChatHistory,
  saveChatHistory,
  startTutorRequest,
  runThroughBridge,
} from "./bridge.js";
import { setLocale, T } from "./i18n.js";

function initialFromName(name) {
  const n = String(name || "").trim();
  return (n ? n[0] : T("ws_student_default").slice(0, 1)).toUpperCase();
}

function formatRunOutput(runStatus) {
  if (!runStatus) return { kind: "empty", text: "" };
  if (runStatus.error) return { kind: "error", text: String(runStatus.error || "") };
  return { kind: "ok", text: (runStatus.outputLines || []).join("\n") };
}

function parseTracebackLineNumbers(errorText) {
  const text = String(errorText || "");
  const out = new Set();
  if (!text.trim()) return out;

  // Python traceback usually contains: File "<string>", line N
  const reFileLine = /File\s+"[^"]+"\s*,\s*line\s+(\d+)/g;
  let m = null;
  while ((m = reFileLine.exec(text))) {
    const n = Number(m[1]);
    if (Number.isFinite(n) && n > 0) out.add(n);
  }

  // Fallback: any "line N" tokens (avoid catching years etc by requiring "line")
  const reLine = /\bline\s+(\d+)\b/g;
  while ((m = reLine.exec(text))) {
    const n = Number(m[1]);
    if (Number.isFinite(n) && n > 0) out.add(n);
  }

  return out;
}

export default function App() {
  const [displayName, setDisplayName] = React.useState(T("ws_student_default"));
  const [trackGoal, setTrackGoal] = React.useState("");
  const [streakDays, setStreakDays] = React.useState(0);
  const [bridgeConnected, setBridgeConnected] = React.useState(false);

  const [profileOpen, setProfileOpen] = React.useState(false);
  const [settingsOpen, setSettingsOpen] = React.useState(false);

  const makeTab = React.useCallback((name) => {
    return {
      id: `${Date.now()}_${Math.random().toString(16).slice(2)}`,
      name: String(name || "main.py"),
      source: "",
      runStatus: null,
      stdin: "",
    };
  }, []);

  const [tabs, setTabs] = React.useState(() => [makeTab("main.py")]);
  const [activeTabId, setActiveTabId] = React.useState("");
  const [learningMap, setLearningMap] = React.useState(() =>
    normalizeLearningMap(null),
  );

  React.useEffect(() => {
    if (!activeTabId && tabs.length) setActiveTabId(tabs[0].id);
  }, [activeTabId, tabs]);

  const hasAnyCode = React.useMemo(() => {
    return tabs.some((t) => String(t?.source || "").trim().length > 0);
  }, [tabs]);

  const activeTab = React.useMemo(() => {
    return tabs.find((t) => t.id === activeTabId) || tabs[0];
  }, [tabs, activeTabId]);

  const source = activeTab?.source ?? "";
  const runStatus = activeTab?.runStatus ?? null;
  const programStdin = activeTab?.stdin ?? "";

  const [mentorMessages, setMentorMessages] = React.useState([]);
  const [mentorLoading, setMentorLoading] = React.useState(false);
  const [mentorError, setMentorError] = React.useState(null);
  const [kodyDockDraft, setKodyDockDraft] = React.useState("");
  const mentorMsgId = React.useRef(0);
  const [actionCards, setActionCards] = React.useState({});
  const lastUndoRef = React.useRef(null);

  const [profileDraft, setProfileDraft] = React.useState({
    name: "",
    goal: "",
    level: "",
    learningStyle: "",
  });
  const [profileSaveMsg, setProfileSaveMsg] = React.useState(null);

  const [settingsView, setSettingsView] = React.useState(null);
  const [settingsDraft, setSettingsDraft] = React.useState({
    theme: "dark",
    language: "ru",
    useWebMain: true,
  });
  const [settingsMsg, setSettingsMsg] = React.useState(null);

  const [providerCatalog, setProviderCatalog] = React.useState([]);
  const [aiDraft, setAiDraft] = React.useState({
    provider: "openrouter",
    model: "",
    apiKeyLocal: "",
    modelIsCustom: false,
  });
  const [aiSnap, setAiSnap] = React.useState(null);
  const [aiSaveBusy, setAiSaveBusy] = React.useState(false);

  const [resetAllBusy, setResetAllBusy] = React.useState(false);

  const refreshShellState = React.useCallback(async () => {
    try {
      const ini = await getInitialState();
      setBridgeConnected(String(ini.bridge || "") === "connected");
      const uname = String(ini.userName || "").trim();
      if (uname) setDisplayName(uname);
      setTrackGoal(String(ini.trackGoal || "").trim());
      const sd = Number(ini.streakDays);
      if (!Number.isNaN(sd)) setStreakDays(sd);

      const pr = await getProfile();
      if (pr.ok && pr.profile) {
        const p = pr.profile;
        const blob = {
          name: String(p.name || ""),
          goal: String(p.goal || ""),
          level: String(p.level || ""),
          learningStyle: String(p.learningStyle || ""),
        };
        setProfileDraft(blob);
        const sdn = Number(p.streakDays);
        if (!Number.isNaN(sdn)) setStreakDays(sdn);
      }

      const cat = await getProviderCatalog();
      const providers = cat?.ok && Array.isArray(cat.providers) ? cat.providers : [];
      setProviderCatalog(providers);

      const st = await getSettings();
      if (st.ok && st.settings) {
        const s = st.settings;
        const prov = String(s.provider || "openrouter");
        const m = String(s.model || "");
        const entry = providers.find((p) => p.id === prov);
        const models = entry?.models ?? [];
        const modelIsCustom = !!(m && (!models.length || !models.includes(m)));
        setSettingsView({
          provider: prov,
          model: m,
          theme: s.theme === "light" ? "light" : "dark",
          language: s.language === "en" ? "en" : "ru",
          useWebMain: s.useWebMain !== false,
          hasApiKey: !!s.hasApiKey,
          maskedApiKey: String(s.maskedApiKey || ""),
          requiresApiKey: s.requiresApiKey !== false && prov.toLowerCase() !== "ollama",
          supportsKeyless: prov.toLowerCase() === "ollama" || s.supportsKeyless === true,
        });
        setSettingsDraft({
          theme: s.theme === "light" ? "light" : "dark",
          language: s.language === "en" ? "en" : "ru",
          useWebMain: s.useWebMain !== false,
        });
        setAiSnap({
          provider: prov,
          model: m,
          hasApiKey: !!s.hasApiKey,
          modelIsCustom,
        });
        setAiDraft((prev) => ({
          ...prev,
          provider: prov,
          model: m,
          apiKeyLocal: "",
          modelIsCustom,
        }));
      }
    } catch (_) {
      /* ignore */
    }
  }, []);

  React.useEffect(() => {
    const ACCENT = {
      accent: "#007acc",
      hover: "#1c8fdc",
      soft: "rgba(0,122,204,0.12)",
      border: "rgba(0,122,204,0.35)",
    };
    document.documentElement.style.setProperty("--accent", ACCENT.accent);
    document.documentElement.style.setProperty("--accent-hover", ACCENT.hover);
    document.documentElement.style.setProperty("--accent-soft", ACCENT.soft);
    document.documentElement.style.setProperty("--accent-border", ACCENT.border);
    document.documentElement.dataset.density = "comfortable";
  }, []);

  React.useEffect(() => {
    setLocale(settingsView?.language || "ru");
  }, [settingsView?.language]);

  React.useEffect(() => {
    let alive = true;
    (async () => {
      await initKodyBridge();
      try {
        await updateStreakOnActivity();
      } catch (_) {
        /* ignore */
      }
      if (!alive) return;
      await refreshShellState();
      try {
        const hist = await loadChatHistory();
        const raw = String(hist?.history || "");
        if (raw) {
          const parsed = JSON.parse(raw);
          if (Array.isArray(parsed)) {
            setMentorMessages(
              parsed
                .filter((m) => m && typeof m === "object")
                .slice(-40)
                .map((m) => ({
                  id: String(m.id || `h-${Date.now()}-${Math.random().toString(16).slice(2)}`),
                  role: String(m.role || "assistant"),
                  action: String(m.action || ""),
                  text: String(m.text || ""),
                  createdAt: String(m.createdAt || new Date().toISOString()),
                })),
            );
          }
        }
      } catch (_) {
        /* ignore */
      }
      // Restore previous workspace state (tabs) if present.
      try {
        const env = await loadWorkspaceState();
        const raw = String(env?.state || "");
        const mapEnv = await loadLearningMap();
        const mapRaw = String(mapEnv?.map || "");
        if (mapRaw) {
          try {
            setLearningMap(normalizeLearningMap(JSON.parse(mapRaw)));
          } catch (_) {
            /* ignore */
          }
        }
        if (raw) {
          const parsed = JSON.parse(raw);
          const nextTabs = Array.isArray(parsed?.tabs) ? parsed.tabs : null;
          const nextActive = String(parsed?.activeTabId || "");
          if (nextTabs && nextTabs.length) {
            const cleaned = nextTabs
              .slice(0, 5)
              .map((t) => ({
                id: String(t?.id || `${Date.now()}_${Math.random().toString(16).slice(2)}`),
                name: String(t?.name || "main.py"),
                source: String(t?.source || ""),
                runStatus: null,
                stdin: String(t?.stdin || ""),
              }));
            setTabs(cleaned);
            if (nextActive && cleaned.some((t) => t.id === nextActive)) {
              setActiveTabId(nextActive);
            } else {
              setActiveTabId(cleaned[0].id);
            }
            return;
          }
        }
      } catch (_) {
        /* ignore */
      }
      setTabs((prev) => (prev.length ? prev : [makeTab("main.py")]));
    })();
    return () => {
      alive = false;
    };
  }, [refreshShellState, makeTab]);

  React.useEffect(() => {
    // Persist chat history (keep small)
    try {
      const trimmed = (Array.isArray(mentorMessages) ? mentorMessages : []).slice(-50);
      void saveChatHistory(trimmed);
    } catch (_) {
      /* ignore */
    }
  }, [mentorMessages]);

  // Autosave workspace state.
  React.useEffect(() => {
    const payload = {
      v: 1,
      activeTabId,
      tabs: tabs.map((t) => ({
        id: t.id,
        name: t.name,
        source: t.source,
        stdin: t.stdin,
      })),
    };
    void saveWorkspaceState(payload);
  }, [tabs, activeTabId]);

  React.useEffect(() => {
    void saveLearningMap(learningMap);
  }, [learningMap]);

  // Expose close-check hooks for PyQt.
  React.useEffect(() => {
    window.kodyAppState = {
      hasUnsavedChanges: () => hasAnyCode,
      clearWorkspaceState: () => {
        void clearWorkspaceState();
      },
    };
    return () => {
      try {
        delete window.kodyAppState;
      } catch (_) {
        /* ignore */
      }
    };
  }, [hasAnyCode]);

  const onRun = React.useCallback(async () => {
    try {
      const result = await runThroughBridge(source, runPython, programStdin);
      const nextStatus = {
        outputLines: Array.isArray(result.output) ? result.output : [],
        error: result.error || null,
        ts: Date.now(),
      };
      setTabs((prev) =>
        prev.map((t) => (t.id === activeTabId ? { ...t, runStatus: nextStatus } : t)),
      );
    } catch (e) {
      const nextStatus = {
        outputLines: [],
        error: String(e?.message || T("lab_status_bridge")),
        ts: Date.now(),
      };
      setTabs((prev) =>
        prev.map((t) => (t.id === activeTabId ? { ...t, runStatus: nextStatus } : t)),
      );
    }
  }, [source, programStdin, activeTabId]);

  const onEditorSourceChange = React.useCallback((nextSource) => {
    setTabs((prev) =>
      prev.map((t) =>
        t.id === activeTabId ? { ...t, source: nextSource, runStatus: null } : t,
      ),
    );
  }, [activeTabId]);

  const onCreateTab = React.useCallback(() => {
    setTabs((prev) => {
      if (prev.length >= 5) return prev;
      const existing = new Set(prev.map((t) => t.name));
      let n = prev.length + 1;
      let name = `file${n}.py`;
      while (existing.has(name)) {
        n += 1;
        name = `file${n}.py`;
      }
      const t = makeTab(name);
      setActiveTabId(t.id);
      return [...prev, t];
    });
  }, [makeTab]);

  const onCloseTab = React.useCallback(
    (tabId) => {
      setTabs((prev) => {
        if (prev.length <= 1) return prev;
        const idx = prev.findIndex((t) => t.id === tabId);
        if (idx < 0) return prev;
        const next = prev.filter((t) => t.id !== tabId);
        if (activeTabId === tabId) {
          const fallback = next[Math.max(0, Math.min(idx, next.length - 1))];
          setActiveTabId(fallback.id);
        }
        return next;
      });
    },
    [activeTabId],
  );

  React.useEffect(() => {
    const onKey = (e) => {
      if ((e.metaKey || e.ctrlKey) && e.key === "Enter") {
        e.preventDefault();
        void onRun();
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [onRun]);

  const aiMentorAvailable = React.useMemo(() => {
    if (!bridgeConnected || !settingsView) return false;
    return !!(settingsView.supportsKeyless || settingsView.hasApiKey);
  }, [bridgeConnected, settingsView]);

  const mentorBusy = mentorLoading;
  const canExplainError = Boolean(String(runStatus?.error || "").trim());

  const askMentor = React.useCallback(
    async (action, fields, ui = {}) => {
      const prepend = Array.isArray(ui.prependMessages) ? ui.prependMessages : [];
      setMentorLoading(true);
      setMentorError(null);
      if (prepend.length) {
        setMentorMessages((prev) => [...prev, ...prepend].slice(-20));
      }
      try {
        const uiLanguage =
          settingsView?.language === "en"
            ? "en"
            : settingsView?.language === "ru"
              ? "ru"
              : "ru";
        const payload = { action, uiLanguage, learningMap, ...(fields || {}) };
        const res = await startTutorRequest(payload);
        if (res?.ok) {
          mentorMsgId.current += 1;
          const id = `a-${Date.now()}-${mentorMsgId.current}`;
          setMentorMessages((prev) =>
            [
              ...prev,
              {
                id,
                role: "assistant",
                action,
                text: String(res.message || "").trim() || "—",
                suggestedLine: res.suggestedLine ?? null,
                suggestedActions: Array.isArray(res.suggestedActions) ? res.suggestedActions : [],
                hint: res.hint ?? null,
                createdAt: new Date().toISOString(),
              },
            ].slice(-20),
          );

          const parsed = parseKodyWorkspaceResponse(
            JSON.stringify({
              message: String(res.message || "").trim() || "—",
              suggestedActions: Array.isArray(res.suggestedActions) ? res.suggestedActions : [],
              hint: res.hint ?? null,
            }),
          );
          const inferred = Array.isArray(ui.inferredActions) ? ui.inferredActions : [];
          const validated = validateWorkspaceActions(parsed.suggestedActions, learningMap, source);
          const fallbackValidated =
            validated.notesActions.length || validated.editorActions.length
              ? validated
              : validateWorkspaceActions(inferred, learningMap, source);
          if (fallbackValidated.notesActions.length || fallbackValidated.editorActions.length) {
            setActionCards((prev) => ({
              ...prev,
              [id]: {
                status: "pending",
                notesActions: fallbackValidated.notesActions,
                editorActions: fallbackValidated.editorActions,
              },
            }));
          }
        } else {
          setMentorError(String(res?.message || "Недоступно."));
        }
      } catch (e) {
        setMentorError(String(e?.message || "Недоступно."));
      } finally {
        setMentorLoading(false);
      }
    },
    [learningMap, settingsView, source],
  );

  const applyCardActions = React.useCallback(
    (msgId) => {
      const card = actionCards[msgId];
      if (!card || card.status !== "pending") return;
      const didEdit = Array.isArray(card.editorActions) && card.editorActions.length > 0;
      const didNotes = Array.isArray(card.notesActions) && card.notesActions.length > 0;

      lastUndoRef.current = {
        tabId: activeTabId,
        source,
        learningMap,
      };

      if (didEdit) {
        const nextSource = applyEditorActions(card.editorActions, source);
        onEditorSourceChange(nextSource);
      }
      if (didNotes) {
        const next = applySuggestedActions(card.notesActions, learningMap);
        setLearningMap(normalizeLearningMap(next));
      }
      setActionCards((prev) => ({ ...prev, [msgId]: { ...card, status: "applied" } }));
      mentorMsgId.current += 1;
      const sid = `s-${Date.now()}-${mentorMsgId.current}`;
      setMentorMessages((prev) =>
        [
          ...prev,
          {
            id: sid,
            role: "system",
            action: "agent_actions_applied",
            text: didEdit && didNotes
              ? T("ws_system_applied_both")
              : didEdit
                ? T("ws_system_applied_code")
                : T("ws_system_added_learning_map"),
            createdAt: new Date().toISOString(),
          },
        ].slice(-20),
      );
    },
    [actionCards, learningMap, source, onEditorSourceChange],
  );

  const onUndoLastApply = React.useCallback(() => {
    const snap = lastUndoRef.current;
    if (!snap) return;
    if (snap.tabId && snap.tabId !== activeTabId) setActiveTabId(snap.tabId);
    onEditorSourceChange(String(snap.source || ""));
    setLearningMap(normalizeLearningMap(snap.learningMap));
    lastUndoRef.current = null;
    mentorMsgId.current += 1;
    const sid = `s-${Date.now()}-${mentorMsgId.current}`;
    setMentorMessages((prev) =>
      [
        ...prev,
        {
          id: sid,
          role: "system",
          action: "undo_applied",
          text: T("ws_system_undone"),
          createdAt: new Date().toISOString(),
        },
      ].slice(-20),
    );
  }, [activeTabId, onEditorSourceChange]);

  const declineCardActions = React.useCallback((msgId) => {
    const card = actionCards[msgId];
    if (!card || card.status !== "pending") return;
    setActionCards((prev) => ({ ...prev, [msgId]: { ...card, status: "declined" } }));
    mentorMsgId.current += 1;
    const sid = `s-${Date.now()}-${mentorMsgId.current}`;
    setMentorMessages((prev) =>
      [
        ...prev,
        {
          id: sid,
          role: "system",
          action: "agent_actions_declined",
          text: T("ws_system_declined"),
          createdAt: new Date().toISOString(),
        },
      ].slice(-20),
    );
  }, [actionCards]);

  const chatBodyRef = React.useRef(null);
  const shouldAutoScrollRef = React.useRef(true);

  const onChatScroll = React.useCallback(() => {
    const el = chatBodyRef.current;
    if (!el) return;
    const bottomGap = el.scrollHeight - el.scrollTop - el.clientHeight;
    shouldAutoScrollRef.current = bottomGap < 80;
  }, []);

  React.useEffect(() => {
    const el = chatBodyRef.current;
    if (!el) return;
    if (!shouldAutoScrollRef.current) return;
    el.scrollTop = el.scrollHeight;
  }, [mentorMessages, mentorLoading, mentorError]);

  const onDockSend = React.useCallback(() => {
    const q = String(kodyDockDraft || "").trim();
    if (!q) return;
    if (!aiMentorAvailable) {
      mentorMsgId.current += 1;
      const sid = `s-${Date.now()}-${mentorMsgId.current}`;
      setMentorMessages((prev) =>
        [
          ...prev,
          {
            id: sid,
            role: "system",
            action: "ai_unavailable",
            text: T("ws_ai_unavailable"),
            createdAt: new Date().toISOString(),
          },
        ].slice(-20),
      );
      return;
    }
    setKodyDockDraft("");
    mentorMsgId.current += 1;
    const uid = `u-${Date.now()}-${mentorMsgId.current}`;
    const m = q.match(
      /(?:^|[\.\!\?\n]\s*|\s)(?:добавь)(?:\s+это)?\s+в\s+(понял|изучаю|не понял|вопросы)\s*:\s*(.+)\s*$/i,
    );
    const secMap = {
      "понял": "understood",
      "изучаю": "studying",
      "не понял": "confused",
      "вопросы": "questions",
    };
    const inferredActions =
      m && m[2]
        ? [
            {
              type: "notes_add_item",
              section: secMap[String(m[1] || "").toLowerCase()] || "studying",
              text: String(m[2] || "").trim(),
            },
          ]
        : [];
    void askMentor(
      "workspace_question",
      {
        userMessage: q,
        activeFileName: activeTab?.name || "main.py",
        currentCode: source,
        stdout: (runStatus?.outputLines || []).join("\n"),
        stderr: String(runStatus?.error || ""),
        runStatus: runStatus ? { ok: !runStatus.error } : null,
      },
      {
        prependMessages: [
          {
            id: uid,
            role: "user",
            action: "workspace_question",
            text: q,
            createdAt: new Date().toISOString(),
          },
        ],
        inferredActions,
      },
    );
  }, [askMentor, kodyDockDraft, source, runStatus, activeTab, aiMentorAvailable]);

  const onQuickExplainError = React.useCallback(() => {
    if (!runStatus?.error) return;
    void askMentor("explain_error", {
      stderr: String(runStatus.error),
      stdout: (runStatus.outputLines || []).join("\n"),
      currentCode: source,
      activeFileName: activeTab?.name || "main.py",
    });
  }, [askMentor, runStatus, source, activeTab]);

  const onQuickHint = React.useCallback(() => {
    void askMentor("workspace_question", {
      userMessage: T("kody_dock_what_next_prompt"),
      currentCode: source,
      activeFileName: activeTab?.name || "main.py",
      stdout: (runStatus?.outputLines || []).join("\n"),
      stderr: String(runStatus?.error || ""),
    });
  }, [askMentor, source, runStatus, activeTab]);

  const onQuickExplainCode = React.useCallback(() => {
    void askMentor("explain_code", {
      currentCode: source,
      activeFileName: activeTab?.name || "main.py",
      stdout: (runStatus?.outputLines || []).join("\n"),
      stderr: String(runStatus?.error || ""),
    });
  }, [askMentor, source, runStatus, activeTab]);

  const onQuickWhatNext = React.useCallback(() => {
    void askMentor("workspace_question", {
      userMessage: T("kody_dock_what_next_prompt"),
      currentCode: source,
      activeFileName: activeTab?.name || "main.py",
      stdout: (runStatus?.outputLines || []).join("\n"),
      stderr: String(runStatus?.error || ""),
    });
  }, [askMentor, source, runStatus, activeTab]);

  const handleSaveProfile = React.useCallback(async () => {
    setProfileSaveMsg(null);
    const res = await saveProfile(profileDraft);
    if (res?.ok) {
      setProfileSaveMsg({ type: "ok", text: T("saved") });
      await refreshShellState();
    } else {
      setProfileSaveMsg({ type: "error", text: T("save_failed") });
    }
  }, [profileDraft, refreshShellState]);

  const handleSaveSettings = React.useCallback(async (overrideDraft) => {
    setSettingsMsg(null);
    // When used as an onClick handler, React may pass the click event here.
    if (
      overrideDraft &&
      typeof overrideDraft === "object" &&
      (typeof overrideDraft.preventDefault === "function" ||
        "nativeEvent" in overrideDraft ||
        "currentTarget" in overrideDraft ||
        "target" in overrideDraft)
    ) {
      overrideDraft = null;
    }
    const payload =
      overrideDraft && typeof overrideDraft === "object"
        ? overrideDraft
        : settingsDraft;
    const res = await saveSettings(payload);
    if (res?.ok) {
      // Save should be silent (no green success banner).
      setSettingsMsg(null);
      if (overrideDraft && typeof overrideDraft === "object") {
        setSettingsDraft((s) => ({ ...s, ...overrideDraft }));
        setSettingsView((v) => (v ? { ...v, ...overrideDraft } : v));
      }
      await refreshShellState();
    } else {
      setSettingsMsg({ type: "error", text: T("save_failed") });
    }
  }, [settingsDraft, refreshShellState]);

  React.useEffect(() => {
    if (!settingsOpen) setSettingsMsg(null);
  }, [settingsOpen]);

  const aiDirty = React.useMemo(() => {
    if (!aiSnap) return true;
    return (
      String(aiDraft.provider || "") !== String(aiSnap.provider || "") ||
      String(aiDraft.model || "") !== String(aiSnap.model || "") ||
      String(aiDraft.apiKeyLocal || "").trim().length > 0
    );
  }, [aiDraft, aiSnap]);

  const handleSaveAiConnection = React.useCallback(async () => {
    setAiSaveBusy(true);
    try {
      const payload = {
        provider: String(aiDraft.provider || "openrouter"),
        model: String(aiDraft.model || ""),
        apiKey: String(aiDraft.apiKeyLocal || "").trim(),
        clearApiKey: false,
      };
      const res = await saveAiConnection(payload);
      if (res?.ok) {
        setAiDraft((s) => ({ ...s, apiKeyLocal: "" }));
        await refreshShellState();
      }
    } finally {
      setAiSaveBusy(false);
    }
  }, [aiDraft, refreshShellState]);

  const handleClearApiKey = React.useCallback(async () => {
    setAiSaveBusy(true);
    try {
      await clearApiKey();
      setAiDraft((s) => ({ ...s, apiKeyLocal: "" }));
      await refreshShellState();
    } finally {
      setAiSaveBusy(false);
    }
  }, [refreshShellState]);

  const handleResetAll = React.useCallback(async () => {
    setResetAllBusy(true);
    try {
      await resetAllWebProgress();
      setMentorMessages([]);
      setMentorError(null);
      setRunStatus(null);
      setProgramStdin("");
    } finally {
      setResetAllBusy(false);
    }
  }, []);

  const learningProgress = {
    lessonTitle: "Workspace",
    phaseTitle: "—",
    stages: [],
    completed: 0,
    total: 0,
  };

  const runBox = formatRunOutput(runStatus);
  const lastAssistant = [...mentorMessages]
    .reverse()
    .find((m) => m && m.role === "assistant" && String(m.text || "").trim());
  const hintText = mentorError
    ? String(mentorError)
    : lastAssistant
      ? String(lastAssistant.text || "").trim()
      : "";

  const lineCount = React.useMemo(() => {
    return Math.max(1, String(source || "").split("\n").length);
  }, [source]);

  const errorLines = React.useMemo(() => {
    return parseTracebackLineNumbers(runStatus?.error || "");
  }, [runStatus]);

  const gutterRef = React.useRef(null);
  const editorRef = React.useRef(null);

  const syncEditorScroll = React.useCallback(() => {
    const g = gutterRef.current;
    const e = editorRef.current;
    if (!g || !e) return;
    g.scrollTop = e.scrollTop;
  }, []);

  React.useEffect(() => {
    // Keep gutter aligned after tab switches / edits.
    const id = requestAnimationFrame(() => syncEditorScroll());
    return () => cancelAnimationFrame(id);
  }, [activeTabId, source, syncEditorScroll]);

  const applyEditorValueWithCursor = React.useCallback(
    (nextValue, nextCursor) => {
      onEditorSourceChange(nextValue);
      const e = editorRef.current;
      if (!e) return;
      requestAnimationFrame(() => {
        try {
          e.focus();
          e.setSelectionRange(nextCursor, nextCursor);
          syncEditorScroll();
        } catch (_) {
          /* ignore */
        }
      });
    },
    [onEditorSourceChange, syncEditorScroll],
  );

  const computeIndentBackspaceFromLine = React.useCallback((lineWhitespace) => {
    const s = String(lineWhitespace || "");
    let col = 0;
    for (let i = 0; i < s.length; i += 1) {
      col += s[i] === "\t" ? 4 : 1;
    }
    if (col <= 0) return 0;
    const removeCols = col % 4 === 0 ? 4 : col % 4;
    // Convert columns back to chars from end (treat tab as 4, prefer removing spaces).
    let colsLeft = removeCols;
    let chars = 0;
    for (let i = s.length - 1; i >= 0 && colsLeft > 0; i -= 1) {
      const w = s[i] === "\t" ? 4 : 1;
      colsLeft -= w;
      chars += 1;
    }
    return Math.max(1, chars);
  }, []);

  const onEditorKeyDown = React.useCallback(
    (e) => {
      const el = editorRef.current;
      if (!el) return;

      // Smart backspace: remove up to 4 spaces if cursor is within indentation.
      if (e.key === "Backspace" && el.selectionStart === el.selectionEnd) {
        const value = String(source || "");
        const pos = el.selectionStart ?? 0;
        const lineStart = value.lastIndexOf("\n", Math.max(0, pos - 1)) + 1;
        const before = value.slice(lineStart, pos);
        if (/^[ \t]+$/.test(before)) {
          const removeChars = computeIndentBackspaceFromLine(before);
          const from = Math.max(lineStart, pos - removeChars);
          const nextValue = value.slice(0, from) + value.slice(pos);
          e.preventDefault();
          applyEditorValueWithCursor(nextValue, from);
          return;
        }
      }

      // Auto-indent: after ":" add +4 spaces, keep current indentation otherwise.
      if (e.key === "Enter" && !e.shiftKey && !e.altKey && !e.metaKey && !e.ctrlKey) {
        const value = String(source || "");
        const start = el.selectionStart ?? 0;
        const end = el.selectionEnd ?? start;
        const lineStart = value.lastIndexOf("\n", Math.max(0, start - 1)) + 1;
        const line = value.slice(lineStart, start);

        const baseIndent = (line.match(/^[ \t]*/)?.[0] ?? "").replace(/\t/g, "    ");
        const trimmed = line.replace(/#.*$/, "").trimEnd();
        const extra = trimmed.endsWith(":") ? "    " : "";
        const indent = baseIndent + extra;

        const nextValue = value.slice(0, start) + "\n" + indent + value.slice(end);
        const nextCursor = start + 1 + indent.length;
        e.preventDefault();
        applyEditorValueWithCursor(nextValue, nextCursor);
      }
    },
    [applyEditorValueWithCursor, source, computeIndentBackspaceFromLine],
  );

  return (
    <main className="kody-window" data-screen="workspace" data-no-hardcoded-demo="true">
      <section className="workspace">
        <aside className="panel left-panel" data-component="WorkspaceSidebar">
          <div className="brand-row">
            <div className="brand">
              <span className="brand-k">K</span>ody
            </div>
          </div>

          <button
            type="button"
            className="profile-card"
            data-bind="profile"
            onClick={() => setProfileOpen(true)}
          >
            <div className="avatar" data-bind="profile.initial">
              {initialFromName(displayName)}
            </div>
            <div>
              <div className="profile-name" data-bind="profile.name">
                {displayName || T("ws_student_default")}
              </div>
              <div className="profile-subtitle" data-bind="profile.subtitle">
                {T("profile_subtitle")}
              </div>
            </div>
          </button>

          <NotesPanel
            displayName={displayName}
            streakDays={streakDays}
            onOpenProfile={() => setProfileOpen(true)}
            onOpenSettings={() => setSettingsOpen(true)}
            learningMap={learningMap}
            onLearningMapChange={(next) => setLearningMap(normalizeLearningMap(next))}
          />

          <footer className="left-footer">
            <div className="streak" data-bind="streak">
              🔥 {streakDays} {T("profile_streak_label")}
            </div>
            <button
              type="button"
              className="icon-btn"
              data-action="settings"
              aria-label={T("settings_title")}
              onClick={() => setSettingsOpen(true)}
            >
              ⚙
            </button>
          </footer>
        </aside>

        <section className="main-grid" data-component="WorkspaceMain">
          <section className="panel editor-panel" data-component="WorkspaceEditor">
            <div className="editor-tabs">
              <div className="tab-strip" role="tablist" aria-label="Файлы">
                {tabs.map((t) => {
                  const active = t.id === activeTabId;
                  return (
                    <div
                      key={t.id}
                      role="tab"
                      aria-selected={active}
                      tabIndex={0}
                      className={`tab ${active ? "active" : ""}`}
                      onClick={() => setActiveTabId(t.id)}
                      onKeyDown={(e) => {
                        if (e.key === "Enter" || e.key === " ") {
                          e.preventDefault();
                          setActiveTabId(t.id);
                        }
                      }}
                    >
                      <span className="tab-emoji">🐍</span>
                      <span className="tab-name">{t.name}</span>
                      <span className="tab-spacer" aria-hidden="true"></span>
                      <button
                        type="button"
                        className="tab-close"
                        aria-label={`Закрыть ${t.name}`}
                        onClick={(e) => {
                          e.preventDefault();
                          e.stopPropagation();
                          onCloseTab(t.id);
                        }}
                      >
                        ×
                      </button>
                    </div>
                  );
                })}
                <button
                  type="button"
                  className="tab-add"
                  aria-label={T("ws_new_tab")}
                  onClick={onCreateTab}
                  disabled={tabs.length >= 5}
                  title={tabs.length >= 5 ? T("ws_max_tabs") : T("ws_new_tab")}
                >
                  +
                </button>
              </div>
              <div className="run-row">
                <button
                  type="button"
                  className="btn-primary"
                  data-action="run-code"
                  onClick={() => void onRun()}
                  title={T("lab_btn_run")}
                >
                  {T("ws_run_btn")}
                </button>
                <button
                  type="button"
                  className="btn btn-sm btn-undo"
                  disabled={!lastUndoRef.current}
                  onClick={onUndoLastApply}
                  title={T("ws_undo_title")}
                >
                  {T("ws_undo_label")}
                </button>
              </div>
            </div>

            <div className="editor-wrap">
              <div ref={gutterRef} className="gutter" aria-hidden="true">
                {Array.from({ length: lineCount }, (_, i) => (
                  <div
                    key={i}
                    className={`gutter-line${errorLines.has(i + 1) ? " gutter-line-error" : ""}`}
                  >
                    {i + 1}
                  </div>
                ))}
              </div>
              <textarea
                ref={editorRef}
                className="code-editor"
                spellCheck={false}
                value={source}
                onChange={(e) => onEditorSourceChange(e.target.value)}
                onScroll={syncEditorScroll}
                onKeyDown={onEditorKeyDown}
                placeholder={T("ws_editor_placeholder")}
              />
            </div>
          </section>

          <section className="panel chat-panel" data-component="WorkspaceChat">
            <div className="chat-header">
              <div className="chat-title">Kody</div>
              <div className="online" style={{ opacity: aiMentorAvailable ? 1 : 0.35 }}></div>
            </div>

            <div
              className="chat-body"
              data-list="chatMessages"
              ref={chatBodyRef}
              onScroll={onChatScroll}
            >
              {mentorMessages.length === 0 ? (
                <div className="msg" data-empty-chat="true">
                  <div className="avatar-sm">K</div>
                  <div className="bubble">
                    {T("ws_chat_empty")}
                  </div>
                </div>
              ) : null}

              {mentorMessages.map((m) => {
                const isUser = m.role === "user";
                const card = actionCards[m.id];
                return (
                  <div key={m.id} className={`msg ${isUser ? "user" : ""}`}>
                    <div className="avatar-sm">{isUser ? initialFromName(displayName) : "K"}</div>
                    <div className="bubble">
                      {m.text}
                      {m.role === "assistant" && card?.status === "pending" ? (
                        <div className="kody-actions-card" data-kind="suggestedActions">
                          <div className="kody-actions-title">
                            {(() => {
                              const n = Array.isArray(card.notesActions) ? card.notesActions.length : 0;
                              const e = Array.isArray(card.editorActions) ? card.editorActions.length : 0;
                              if (e && n) return T("ws_actions_title_both");
                              if (e) return T("ws_actions_title_code");
                              return T("ws_actions_title_notes");
                            })()}
                          </div>
                          <div className="kody-actions-list">
                            {(Array.isArray(card.editorActions) ? card.editorActions : []).map((a, idx) => (
                              <div key={`e-${idx}`} className="kody-actions-row">
                                <span className="kody-actions-sec">
                                  {a.type === "editor_replace_lines"
                                    ? T("ws_action_edit")
                                    : a.type === "editor_insert_after_line"
                                      ? T("ws_action_insert")
                                      : T("ws_action_code")}
                                  :
                                </span>
                                <span className="kody-actions-text">
                                  {a.type === "editor_replace_lines"
                                    ? `строки ${a.startLine}–${a.endLine}`
                                    : a.type === "editor_insert_after_line"
                                      ? a.line === 0
                                        ? T("ws_insert_at_top")
                                        : `${T("ws_after_line")} ${a.line}`
                                      : ""}
                                </span>
                              </div>
                            ))}

                            {(Array.isArray(card.notesActions) ? card.notesActions : []).map((a, idx) => (
                              <div key={`n-${idx}`} className="kody-actions-row">
                                <span className="kody-actions-sec">
                                  {a.type === "notes_add_item"
                                    ? T("ws_action_add")
                                    : a.type === "notes_move_item"
                                      ? T("ws_action_move")
                                      : a.type === "notes_update_item"
                                        ? T("ws_action_update")
                                        : T("ws_action_code")}
                                  :
                                </span>
                                <span className="kody-actions-text">
                                  {(() => {
                                    const secLabel = (sec) => {
                                      if (sec === "understood") return T("ws_section_understood");
                                      if (sec === "studying") return T("ws_section_studying");
                                      if (sec === "confused") return T("ws_section_confused");
                                      if (sec === "questions") return T("ws_section_questions");
                                      return String(sec || "—");
                                    };
                                    if (a.type === "notes_add_item") {
                                      return `${secLabel(a.section)} → ${a.text}`;
                                    }
                                    if (a.type === "notes_move_item") {
                                      return `${secLabel(a.from)} → ${secLabel(a.to)} · ${a.itemId}`;
                                    }
                                    if (a.type === "notes_update_item") {
                                      return `· ${a.itemId} → ${a.text}`;
                                    }
                                    return String(a.text || a.itemId || "");
                                  })()}
                                </span>
                              </div>
                            ))}
                          </div>
                          <div className="kody-actions-btns">
                            <button
                              type="button"
                              className="btn-primary btn-sm"
                              onClick={() => applyCardActions(m.id)}
                            >
                              {T("ws_apply")}
                            </button>
                            <button
                              type="button"
                              className="btn btn-sm"
                              onClick={() => declineCardActions(m.id)}
                            >
                              {T("ws_decline")}
                            </button>
                          </div>
                        </div>
                      ) : null}
                    </div>
                  </div>
                );
              })}

              {mentorLoading ? (
                <div className="msg">
                  <div className="avatar-sm">K</div>
                  <div className="bubble">{T("ws_chat_thinking")}</div>
                </div>
              ) : null}
            </div>

            <form
              className="chat-input-row"
              data-action="send-workspace-question"
              onSubmit={(e) => {
                e.preventDefault();
                if (mentorBusy || !aiMentorAvailable) return;
                onDockSend();
              }}
            >
              <div className="chat-input-wrap">
                <input
                  className="chat-input"
                  data-bind="chat.draft"
                  placeholder={T("ws_chat_placeholder")}
                  value={kodyDockDraft}
                  onChange={(e) => setKodyDockDraft(e.target.value)}
                  disabled={mentorBusy || !aiMentorAvailable}
                />
                <button
                  className="send-btn"
                  type="submit"
                  aria-label="Отправить"
                  disabled={mentorBusy || !aiMentorAvailable || !String(kodyDockDraft || "").trim()}
                >
                  ➤
                </button>
              </div>
            </form>
          </section>
        </section>

        <aside className="right-panel" data-component="WorkspaceRuntimePanel">
          <section className="runtime-card" data-panel="output">
            <div className="card-head">
              <svg
                className="card-icon"
                viewBox="0 0 24 24"
                width="16"
                height="16"
                aria-hidden="true"
              >
                <path
                  d="M4 6.75C4 5.784 4.784 5 5.75 5h12.5C19.216 5 20 5.784 20 6.75v10.5c0 .966-.784 1.75-1.75 1.75H5.75C4.784 19 4 18.216 4 17.25V6.75Zm2.25.75a.75.75 0 0 0 0 1.5h.01a.75.75 0 0 0 0-1.5h-.01Zm2 0a.75.75 0 0 0 0 1.5h.01a.75.75 0 0 0 0-1.5h-.01Zm2 0a.75.75 0 0 0 0 1.5h.01a.75.75 0 0 0 0-1.5h-.01ZM7.1 12.03a.75.75 0 0 1 1.06 0l1.72 1.72a.75.75 0 0 1 0 1.06l-1.72 1.72a.75.75 0 1 1-1.06-1.06L8.29 14.5l-1.19-1.19a.75.75 0 0 1 0-1.06Zm4.15 4.97a.75.75 0 0 1 .75-.75h4a.75.75 0 0 1 0 1.5h-4a.75.75 0 0 1-.75-.75Z"
                  fill="currentColor"
                />
              </svg>
              {T("output_title")}
            </div>
            <div className="output-box" data-bind="run.stdout">
              {runBox.kind === "empty" ? (
                <span data-empty-output="true">{T("ws_output_empty")}</span>
              ) : runBox.kind === "error" ? (
                <span style={{ color: "var(--danger)" }}>{runBox.text}</span>
              ) : (
                runBox.text || <span data-empty-output="true">{T("ws_output_no_output")}</span>
              )}
            </div>
          </section>

          <div className="right-fill"></div>
        </aside>
      </section>

      <ProfileModal
        open={profileOpen}
        onClose={() => setProfileOpen(false)}
        canClose={!mentorBusy}
        draft={profileDraft}
        onDraftChange={setProfileDraft}
        onSaveProfile={handleSaveProfile}
        saveStatus={profileSaveMsg}
        learningProgress={learningProgress}
        streakDays={streakDays}
        streakHintEmpty={T("streak_hint")}
        bridgeConnected={bridgeConnected}
      />

      <SettingsModal
        open={settingsOpen}
        onClose={() => setSettingsOpen(false)}
        canClose={!mentorBusy && !aiSaveBusy && !resetAllBusy}
        bridgeConnected={bridgeConnected}
        settings={settingsView}
        onSaveSettings={handleSaveSettings}
        settingsDraft={settingsDraft}
        onSettingsDraftChange={setSettingsDraft}
        providerCatalog={providerCatalog}
        aiDraft={aiDraft}
        onAiDraftChange={setAiDraft}
        aiDirty={aiDirty}
        onSaveAiConnection={handleSaveAiConnection}
        onClearApiKey={handleClearApiKey}
        aiSaveBusy={aiSaveBusy}
        onResetLesson={null}
        onResetAll={handleResetAll}
        resetLessonBusy={false}
        resetAllBusy={resetAllBusy}
        settingsMsg={settingsMsg}
        currentLessonLabel="sandbox"
      />
    </main>
  );
}

