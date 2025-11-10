import Anthropic from "@anthropic-ai/sdk";
import { logger } from "./logger";
import { TokenBucket } from "./rate_limiter";

const client = new Anthropic({ apiKey: process.env.CLAUDE_API_KEY });

const MODEL = process.env.ANTHROPIC_MODEL || "claude-3-5-sonnet-20241022";
const MAX_TOKENS = Number(process.env.LLM_MAX_TOKENS || 800);
const TEMPERATURE = Number(process.env.LLM_TEMPERATURE || 0.2);

// Dakikada istek (RPM) ve token (TPM) limiti
const RPM = Number(process.env.LLM_RATE_LIMIT_RPM || 60);
const TPM = Number(process.env.LLM_RATE_LIMIT_TPM || 180000);

// Basit kova: istek başı 1 token; ayrıca "tahmini prompt+maxTokens" ile token kovası
const reqBucket = new TokenBucket({ capacity: RPM, refillPerSec: RPM / 60 });
const tokBucket = new TokenBucket({ capacity: TPM, refillPerSec: TPM / 60 });

type GenArgs = {
  system?: string;
  prompt: string;
  maxTokens?: number;
  temperature?: number;
  metadata?: Record<string, unknown>;
};

async function sleep(ms: number) {
  return new Promise(r => setTimeout(r, ms));
}

async function withRetry<T>(fn: () => Promise<T>, label: string, maxRetry = 5): Promise<T> {
  let attempt = 0;
  while (true) {
    try {
      return await fn();
    } catch (err: any) {
      attempt++;
      const code = err?.status || err?.code || "UNKNOWN";
      const retriable = [408, 429, 500, 502, 503, 504, "RATE_LIMIT", "ECONNRESET"].includes(code);
      logger.warn(`LLM call failed (${label})`, { attempt, code, message: err?.message });

      if (!retriable || attempt >= maxRetry) {
        logger.error(`LLM call giving up (${label})`, { attempt, code });
        throw err;
      }
      const backoff = Math.min(2000 * Math.pow(2, attempt - 1), 15000);
      await sleep(backoff);
    }
  }
}

export default {
  /**
   * Tek noktadan LLM çağrısı.
   * - Rate limit korunur (RPM/TPM)
   * - Retry + exponential backoff
   * - Basit logging
   */
  async generate(args: GenArgs) {
    const { system = "", prompt, metadata, maxTokens = MAX_TOKENS, temperature = TEMPERATURE } = args;

    // Tahmini token maliyeti: prompt ~4 tok/kelime varsayımıyla kaba bir hesap
    const estTokens = Math.min(Math.ceil(prompt.split(/\s+/).length * 4) + maxTokens, TPM / 4);

    // Rate limit kovalardan izin al
    await reqBucket.remove(1);
    await tokBucket.remove(estTokens);

    const startedAt = Date.now();
    logger.info("LLM.generate.start", { model: MODEL, maxTokens, temperature, estTokens, metadata });

    const response = await withRetry(async () => {
      return client.messages.create({
        model: MODEL,
        system,
        messages: [{ role: "user", content: prompt }],
        max_tokens: maxTokens,
        temperature
      });
    }, "messages.create");

    const durationMs = Date.now() - startedAt;
    const text = response?.content?.[0]?.text ?? "";

    logger.info("LLM.generate.end", { durationMs, usage: (response as any)?.usage, textPreview: text.slice(0, 120) });

    return { text, raw: response };
  }
};
