/**
 * Привязка QWebChannel.
 * В режиме без desktop bridge поддерживается только sandbox (без уроков).
 */

/**
 * Инициализация после загрузки страницы; кладём bridge в window.__kodyBridge.
 */
export function initKodyBridge() {
  return new Promise((resolve) => {
    if (typeof qt === "undefined" || typeof QWebChannel === "undefined") {
      resolve(null);
      return;
    }
    try {
      new QWebChannel(qt.webChannelTransport, (channel) => {
        const bridge = channel.objects.kodyBridge || null;
        window.__kodyBridge = bridge;
        setupTutorBridge(bridge);
        resolve(bridge);
      });
    } catch (_) {
      resolve(null);
    }
  });
}

function hasBridge() {
  const b = window.__kodyBridge;
  return b && typeof b === "object";
}

/** Qt WebChannel: последний аргумент — колбэк с результатом. */
function callBridgeResult(slot, ...args) {
  return new Promise((resolve) => {
    const b = window.__kodyBridge;
    if (!b || typeof b[slot] !== "function") {
      resolve(null);
      return;
    }
    try {
      b[slot](...args, (result) => {
        resolve(result != null ? result : "");
      });
    } catch (_) {
      resolve(null);
    }
  });
}

function callBridgeVoid(slot, ...args) {
  try {
    const b = window.__kodyBridge;
    if (!b || typeof b[slot] !== "function") return;
    b[slot](...args);
  } catch (_) {
    /* ignore */
  }
}

function parseJson(str, fallback) {
  try {
    return JSON.parse(str || "{}");
  } catch (_) {
    return fallback ?? {};
  }
}

const LS_PROFILE = "kody.web.profile.v1";
const LS_SETTINGS = "kody.web.settings.v1";
const LS_LESSON_PROG = "kody.web.lessonProgress.v1";

function fallbackInitialState() {
  return {
    locale: "ru",
    userName: "Студент",
    trackGoal: "",
    streakLabel: "",
    streakDays: 0,
    currentLessonId: "",
    provider: "unknown",
    model: "",
    theme: "dark",
    language: "ru",
    useWebMain: true,
    bridge: "offline",
  };
}

export async function getInitialState() {
  const raw = await callBridgeResult("getInitialState");
  if (raw == null || raw === "") {
    const fp = parseJson(localStorage.getItem(LS_PROFILE) || "{}", {});
    const fs = fallbackInitialState();
    if (fp.name) fs.userName = fp.name;
    if (fp.goal !== undefined) fs.trackGoal = fp.goal;
    return fs;
  }
  return { ...fallbackInitialState(), ...parseJson(String(raw), {}) };
}

export async function getProfile() {
  if (!hasBridge() || typeof window.__kodyBridge.getProfile !== "function") {
    const blob = parseJson(localStorage.getItem(LS_PROFILE) || "{}", {});
    return {
      ok: true,
      profile: {
        name: blob.name ?? "",
        goal: blob.goal ?? "",
        level: blob.level ?? "",
        learningStyle: blob.learningStyle ?? "",
        currentLessonId: "",
        streakDays: Number(blob.streakDays) || 0,
        streakLabel: blob.streakLabel ?? "",
      },
    };
  }
  const txt = await callBridgeResult("getProfile");
  return parseJson(txt, { ok: false, message: "empty" });
}

export async function saveProfile(profileObj) {
  const payload =
    typeof profileObj === "string"
      ? profileObj
      : JSON.stringify(profileObj ?? {});
  if (!hasBridge() || typeof window.__kodyBridge.saveProfile !== "function") {
    try {
      const cur = parseJson(localStorage.getItem(LS_PROFILE) || "{}", {});
      const next = { ...cur, ...parseJson(payload, {}) };
      localStorage.setItem(LS_PROFILE, JSON.stringify(next));
      return { ok: true, offline: true };
    } catch (_) {
      return { ok: false, message: "localStorage" };
    }
  }
  const txt = await callBridgeResult("saveProfile", payload);
  return parseJson(txt, { ok: false });
}

export async function getSettings() {
  if (!hasBridge() || typeof window.__kodyBridge.getSettings !== "function") {
    const blob = parseJson(localStorage.getItem(LS_SETTINGS) || "{}", {});
    const prov = String(blob.provider ?? "unknown");
    const ollama = prov.toLowerCase() === "ollama";
    return {
      ok: true,
      settings: {
        provider: prov,
        model: blob.model ?? "",
        theme: blob.theme ?? "dark",
        language: blob.language ?? "ru",
        useWebMain: blob.useWebMain !== false,
        hasApiKey: !!blob.hasApiKey,
        maskedApiKey: blob.maskedApiKey ?? "",
        requiresApiKey: !ollama,
        supportsKeyless: ollama,
      },
    };
  }
  const txt = await callBridgeResult("getSettings");
  return parseJson(txt, { ok: false });
}

export async function saveSettings(settingsObj) {
  const payload =
    typeof settingsObj === "string"
      ? settingsObj
      : JSON.stringify(settingsObj ?? {});
  if (!hasBridge() || typeof window.__kodyBridge.saveSettings !== "function") {
    try {
      const cur = parseJson(localStorage.getItem(LS_SETTINGS) || "{}", {});
      const next = { ...cur, ...parseJson(payload, {}) };
      localStorage.setItem(LS_SETTINGS, JSON.stringify(next));
      return { ok: true, offline: true };
    } catch (_) {
      return { ok: false, message: "localStorage" };
    }
  }
  const txt = await callBridgeResult("saveSettings", payload);
  return parseJson(txt, { ok: false });
}

export async function getAiConnection() {
  if (!hasBridge() || typeof window.__kodyBridge.getAiConnection !== "function") {
    const s = await getSettings();
    return s.ok
      ? {
          ok: true,
          provider: s.settings.provider,
          model: s.settings.model,
          hasApiKey: !!s.settings.hasApiKey,
          maskedApiKey: s.settings.maskedApiKey ?? "",
          requiresApiKey: !!s.settings.requiresApiKey,
          supportsKeyless: !!s.settings.supportsKeyless,
        }
      : { ok: false };
  }
  const txt = await callBridgeResult("getAiConnection");
  return parseJson(txt, { ok: false });
}

/** Контекст наставника (профиль + текущий урок); без секретов. */
export async function getTutorContext() {
  if (!hasBridge() || typeof window.__kodyBridge.getTutorContext !== "function") {
    return { ok: false, offline: true };
  }
  const txt = await callBridgeResult("getTutorContext");
  return parseJson(String(txt ?? "{}"), { ok: false });
}

export async function saveAiConnection(obj) {
  const payload =
    typeof obj === "string" ? obj : JSON.stringify(obj ?? {});
  if (
    !hasBridge() ||
    typeof window.__kodyBridge.saveAiConnection !== "function"
  ) {
    return {
      ok: false,
      message: "Сохранение ключа и провайдера доступно только с мостом Qt.",
    };
  }
  const txt = await callBridgeResult("saveAiConnection", payload);
  return parseJson(String(txt ?? "{}"), { ok: false });
}

export async function clearApiKey() {
  if (!hasBridge() || typeof window.__kodyBridge.clearApiKey !== "function") {
    return {
      ok: false,
      message: "Очистка ключа доступна только с мостом Qt.",
    };
  }
  const txt = await callBridgeResult("clearApiKey");
  return parseJson(String(txt ?? "{}"), { ok: false });
}

/** Каталог провайдеров и пресетов моделей (Python, как в онбординге). */
export async function getProviderCatalog() {
  if (
    !hasBridge() ||
    typeof window.__kodyBridge.getProviderCatalog !== "function"
  ) {
    return { ok: true, providers: [] };
  }
  const txt = await callBridgeResult("getProviderCatalog");
  return parseJson(String(txt ?? "{}"), { ok: false, providers: [] });
}

export async function resetLessonProgress(lessonId) {
  const id = String(lessonId || "").trim();
  if (
    !hasBridge() ||
    typeof window.__kodyBridge.resetLessonProgress !== "function"
  ) {
    try {
      const raw = parseJson(localStorage.getItem(LS_LESSON_PROG) || "{}", {});
      const lessons =
        typeof raw.lessons === "object" && raw.lessons !== null ? raw.lessons : {};
      if (id in lessons) delete lessons[id];
      localStorage.setItem(LS_LESSON_PROG, JSON.stringify({ lessons }));
      return { ok: true, offline: true };
    } catch (_) {
      return { ok: false, message: "localStorage" };
    }
  }
  const txt = await callBridgeResult("resetLessonProgress", id);
  return parseJson(txt, { ok: false });
}

export async function resetAllWebProgress() {
  if (!hasBridge() || typeof window.__kodyBridge.resetAllWebProgress !== "function") {
    try {
      localStorage.setItem(LS_LESSON_PROG, JSON.stringify({ lessons: {} }));
      return { ok: true, offline: true };
    } catch (_) {
      return { ok: false };
    }
  }
  const txt = await callBridgeResult("resetAllWebProgress");
  return parseJson(txt, { ok: false });
}

export async function updateStreakOnActivity() {
  if (
    !hasBridge() ||
    typeof window.__kodyBridge.updateStreakOnActivity !== "function"
  ) {
    return { ok: false, streakDays: 0, offline: true };
  }
  const txt = await callBridgeResult("updateStreakOnActivity");
  return parseJson(txt, { ok: false, streakDays: 0 });
}

export async function loadWorkspaceState() {
  if (!hasBridge() || typeof window.__kodyBridge.loadWorkspaceState !== "function") {
    return { ok: true, state: "" };
  }
  const txt = await callBridgeResult("loadWorkspaceState");
  return parseJson(String(txt ?? "{}"), { ok: true, state: "" });
}

export async function saveWorkspaceState(stateObj) {
  const payload = typeof stateObj === "string" ? stateObj : JSON.stringify(stateObj ?? {});
  if (!hasBridge() || typeof window.__kodyBridge.saveWorkspaceState !== "function") {
    return { ok: false, offline: true };
  }
  const txt = await callBridgeResult("saveWorkspaceState", payload);
  return parseJson(String(txt ?? "{}"), { ok: false });
}

export async function clearWorkspaceState() {
  if (!hasBridge() || typeof window.__kodyBridge.clearWorkspaceState !== "function") {
    return { ok: false, offline: true };
  }
  const txt = await callBridgeResult("clearWorkspaceState");
  return parseJson(String(txt ?? "{}"), { ok: false });
}

export async function loadLearningMap() {
  if (!hasBridge() || typeof window.__kodyBridge.loadLearningMap !== "function") {
    return { ok: true, map: "" };
  }
  const txt = await callBridgeResult("loadLearningMap");
  return parseJson(String(txt ?? "{}"), { ok: true, map: "" });
}

export async function saveLearningMap(mapObj) {
  const payload = typeof mapObj === "string" ? mapObj : JSON.stringify(mapObj ?? {});
  if (!hasBridge() || typeof window.__kodyBridge.saveLearningMap !== "function") {
    return { ok: false, offline: true };
  }
  const txt = await callBridgeResult("saveLearningMap", payload);
  return parseJson(String(txt ?? "{}"), { ok: false });
}

export async function loadChatHistory() {
  if (!hasBridge() || typeof window.__kodyBridge.loadChatHistory !== "function") {
    return { ok: true, history: "" };
  }
  const txt = await callBridgeResult("loadChatHistory");
  return parseJson(String(txt ?? "{}"), { ok: true, history: "" });
}

export async function saveChatHistory(historyList) {
  const payload =
    typeof historyList === "string" ? historyList : JSON.stringify(historyList ?? []);
  if (!hasBridge() || typeof window.__kodyBridge.saveChatHistory !== "function") {
    return { ok: false, offline: true };
  }
  const txt = await callBridgeResult("saveChatHistory", payload);
  return parseJson(String(txt ?? "{}"), { ok: false });
}

export async function getCurriculum() {
  if (!hasBridge() || typeof window.__kodyBridge.getCurriculum !== "function") {
    return { ok: false, code: "no_lessons", message: "Уроки удалены." };
  }
  const txt = await callBridgeResult("getCurriculum");
  return parseJson(String(txt ?? "{}"), { ok: false, error: "empty" });
}

export async function getLesson(lessonId) {
  const id = String(lessonId || "").trim();
  if (!hasBridge() || typeof window.__kodyBridge.getLesson !== "function") {
    return { ok: false, error: "lesson_not_found", lessonId: id };
  }
  const txt = await callBridgeResult("getLesson", id);
  return parseJson(txt, { ok: false, error: "empty" });
}

export async function getCurrentLessonId() {
  if (!hasBridge()) return "";
  const txt = await callBridgeResult("getCurrentLessonId");
  const obj = parseJson(txt, {});
  return String(obj.lessonId ?? obj.lesson_id ?? "").trim();
}

export function setCurrentLessonId(lessonId) {
  const id = String(lessonId || "").trim();
  callBridgeVoid("setCurrentLessonId", id);
}

export function saveLessonProgress(lessonId, progressObj) {
  const payload =
    typeof progressObj === "string"
      ? progressObj
      : JSON.stringify(progressObj ?? {});
  callBridgeVoid("saveLessonProgress", String(lessonId || "").trim(), payload);
}

export async function loadLessonProgress(lessonId) {
  if (!hasBridge()) return {};
  const txt = await callBridgeResult(
    "loadLessonProgress",
    String(lessonId || "").trim(),
  );
  return parseJson(txt, {});
}

/** Запуск кода: QObject.runCode(code, stdin) или fallback-симулятор. */
export function runThroughBridge(code, runPythonSimulator, stdinText = "") {
  const b = window.__kodyBridge;
  const stdin = String(stdinText ?? "");
  if (b && typeof b.runCode === "function") {
    return new Promise((resolve) => {
      b.runCode(code, stdin, (jsonStr) => {
        try {
          const r = JSON.parse(jsonStr || "{}");
          const stderr = String(r.stderr || "");
          const ok = !!r.success;
          resolve({
            output: String(r.stdout || "").replace(/\r\n/g, "\n").split("\n"),
            error:
              ok
                ? null
                : r.timeout === true || String(r.timeout || "").toLowerCase() === "true"
                  ? "Таймаут (5 с)"
                  : stderr || r.message || "Ошибка запуска Python",
          });
        } catch (e) {
          resolve({
            output: [],
            error: String(e.message || "parse bridge"),
          });
        }
      });
    });
  }
  const sim =
    typeof runPythonSimulator === "function"
      ? runPythonSimulator(code, { stdinText: stdin })
      : { output: [], error: "Нет симулятора" };
  return Promise.resolve({
    output: Array.isArray(sim.output) ? sim.output : [],
    error: sim.error || null,
  });
}

/** Ожидающие ответы startTutorRequest по requestId (async, не блокирует Qt GUI). */
const tutorPending = new Map();
let tutorWired = false;

/**
 * Подписка на сигнал tutorFinished (Qt WebChannel).
 * v1.2: сюда же можно добавить tutorChunk для стриминга.
 */
export function setupTutorBridge(bridge) {
  if (!bridge || tutorWired) return;
  if (typeof bridge.tutorFinished?.connect !== "function") return;
  tutorWired = true;
  bridge.tutorFinished.connect((requestId, jsonStr) => {
    const fn = tutorPending.get(String(requestId || ""));
    if (fn) {
      tutorPending.delete(String(requestId || ""));
      fn(
        parseJson(String(jsonStr ?? "{}"), {
          ok: false,
          code: "empty",
          message: "Пустой ответ.",
        }),
      );
    }
  });
}

export function startTutorRequest(payloadObj) {
  const payload =
    typeof payloadObj === "string"
      ? payloadObj
      : JSON.stringify(payloadObj ?? {});
  if (
    !hasBridge() ||
    typeof window.__kodyBridge.startTutorRequest !== "function"
  ) {
    return Promise.resolve({
      ok: false,
      code: "offline",
      message: "AI-наставник недоступен без desktop bridge.",
    });
  }
  setupTutorBridge(window.__kodyBridge);
  const requestId = `t${Date.now()}-${Math.random().toString(36).slice(2, 10)}`;
  return new Promise((resolve) => {
    const to = window.setTimeout(() => {
      if (tutorPending.has(requestId)) {
        tutorPending.delete(requestId);
        resolve({
          ok: false,
          code: "timeout",
          message: "Таймаут ответа Kody.",
        });
      }
    }, 120000);
    tutorPending.set(requestId, (res) => {
      window.clearTimeout(to);
      resolve(res);
    });
    try {
      window.__kodyBridge.startTutorRequest(requestId, payload);
    } catch (e) {
      window.clearTimeout(to);
      tutorPending.delete(requestId);
      resolve({
        ok: false,
        code: "bridge_error",
        message: String(e?.message || "bridge"),
      });
    }
  });
}

/** @deprecated используй startTutorRequest — оставлено для совместимости импортов */
export async function askTutor(payloadObj) {
  return startTutorRequest(payloadObj);
}
