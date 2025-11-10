// tools/logger.ts
export type LogLevel = "debug" | "info" | "warn" | "error";

function fmt(level: LogLevel, msg: string, meta?: unknown) {
  const ts = new Date().toISOString();
  const base = `[${ts}] [${level.toUpperCase()}] ${msg}`;
  if (meta === undefined) return base;
  try { return `${base} | ${JSON.stringify(meta)}`; }
  catch { return `${base} | [unserializable-meta]`; }
}

export const logger = {
  debug: (m: string, meta?: unknown) => process.env.NODE_ENV !== "production" && console.debug(fmt("debug", m, meta)),
  info:  (m: string, meta?: unknown) => console.log(fmt("info", m, meta)),
  warn:  (m: string, meta?: unknown) => console.warn(fmt("warn", m, meta)),
  error: (m: string, meta?: unknown) => console.error(fmt("error", m, meta)),
};
