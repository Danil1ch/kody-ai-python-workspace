/**
 * Убирает «лёгкий» markdown из строк для plain UI (без полноценного рендерера).
 */
export function stripMarkdownLite(s) {
  if (s == null) return "";
  let t = String(s);
  t = t.replace(/\*\*([^*]+)\*\*/g, "$1");
  t = t.replace(/\*([^*]+)\*/g, "$1");
  t = t.replace(/`([^`]+)`/g, "$1");
  return t.trim();
}

export function truncatePlain(s, maxLen = 140) {
  const t = String(s ?? "").trim();
  if (t.length <= maxLen) return t;
  return `${t.slice(0, Math.max(0, maxLen - 1)).trimEnd()}…`;
}
