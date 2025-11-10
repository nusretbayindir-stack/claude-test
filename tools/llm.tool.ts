// tools/llm.tool.ts
import Anthropic, { MessageStream } from "@anthropic-ai/sdk";
import { logger } from "./logger";
import { TokenBucket } from "./rate_limiter";

const client = new Anthropic({ apiKey: process.env.CLAUDE_API_KEY });

const MODEL = process.env.ANTHROPIC_MODEL || "claude-3-5-sonnet-20241022";
const MAX_TOKENS = Number(process.env.LLM_MAX_TOKENS ?? 800);
const TEMPERATURE = Number(process.env.LLM_TEMPERATURE ?? 0.2);

// Rate limits
const RPM = Number(process.env.LLM_RATE_LIMIT_RPM ?? 60);
const TPM = Number(process.env.LLM_RATE_LIMIT_TPM ?? 180000);
const reqBucket = new TokenBucket({ capacity: RPM, refillPerSec: RPM / 60 });
const tokBucket = new TokenBucket({ capacity: TPM, refillPerSec: TPM / 60 });

// Circuit Breaker - Fixed with atomic state management
class CircuitBreaker {
  private consecutiveErrors = 0;
  private blockedUntil = 0;
  private readonly threshold: number;
  private readonly cooldownMs: number;
  private mutex = Promise.resolve();

  constructor(threshold: number, cooldownMs: number) {
    this.threshold = threshold;
    this.cooldownMs = cooldownMs;
  }

  async execute<T>(fn: () => Promise<T>): Promise<T> {
    // Check if circuit is open (blocking)
    await this.guardCircuit();

    try {
      const result = await fn();
      this.onSuccess();
      return result;
    } catch (err) {
      this.onFailure();
      throw err;
    }
  }

  private async guardCircuit(): Promise<void> {
    const now = Date.now();
    if (now < this.blockedUntil) {
      const waitMs = this.blockedUntil - now;
      logger.warn("Circuit breaker is OPEN. Blocking request.", {
        waitMs,
        consecutiveErrors: this.consecutiveErrors,
      });
      throw new Error(
        `Circuit breaker is open. Retry after ${waitMs}ms. Too many consecutive errors.`
      );
    }
  }

  private onSuccess(): void {
    // Use mutex to prevent race conditions
    this.mutex = this.mutex.then(async () => {
      if (this.consecutiveErrors > 0) {
        logger.info("Circuit breaker reset after successful request.", {
          previousErrors: this.consecutiveErrors,
        });
        this.consecutiveErrors = 0;
      }
    });
  }

  private onFailure(): void {
    // Use mutex to prevent race conditions
    this.mutex = this.mutex.then(async () => {
      this.consecutiveErrors++;
      logger.warn("Circuit breaker recorded failure.", {
        consecutiveErrors: this.consecutiveErrors,
        threshold: this.threshold,
      });

      if (this.consecutiveErrors >= this.threshold) {
        this.blockedUntil = Date.now() + this.cooldownMs;
        logger.error("Circuit breaker TRIPPED!", {
          consecutiveErrors: this.consecutiveErrors,
          cooldownMs: this.cooldownMs,
          blockedUntil: new Date(this.blockedUntil).toISOString(),
        });
        // Reset counter after tripping
        this.consecutiveErrors = 0;
      }
    });
  }

  getState() {
    const now = Date.now();
    const isOpen = now < this.blockedUntil;
    return {
      isOpen,
      consecutiveErrors: this.consecutiveErrors,
      blockedUntil: isOpen ? new Date(this.blockedUntil).toISOString() : null,
      threshold: this.threshold,
      cooldownMs: this.cooldownMs,
    };
  }
}

const CB_THRESHOLD = Number(process.env.LLM_CB_ERROR_THRESHOLD ?? 6);
const CB_COOLDOWN_MS = Number(process.env.LLM_CB_COOLDOWN_MS ?? 20000);
const circuitBreaker = new CircuitBreaker(CB_THRESHOLD, CB_COOLDOWN_MS);

type GenArgs = {
  system?: string;
  prompt: string;
  maxTokens?: number;
  temperature?: number;
  metadata?: Record<string, unknown>;
};

type StreamArgs = GenArgs & {
  onToken: (chunk: string) => void;
};

async function sleep(ms: number) {
  return new Promise((r) => setTimeout(r, ms));
}

function isRetriable(err: any): boolean {
  const code = err?.status || err?.code;
  return [
    408, 409, 429, 500, 502, 503, 504, "RATE_LIMIT", "ETIMEDOUT", "ECONNRESET",
  ].includes(code);
}

/**
 * Improved token estimation using tiktoken-like heuristics
 * More accurate than simple word count
 */
function estTokens(text: string, maxTokens: number): number {
  // Better estimation: average ~1.3 tokens per word for English text
  // For code, it's closer to 1.5-2 tokens per word
  const words = text.split(/\s+/).length;

  // Count special characters that typically map to tokens
  const specialChars = (text.match(/[{}[\]()<>.,;:!?'"\\\/\-_+=*&^%$#@]/g) || []).length;

  // Rough estimate: words * 1.3 + special chars * 0.5
  const inputTokens = Math.ceil(words * 1.3 + specialChars * 0.5);

  // Add system message overhead estimate (if present)
  const systemOverhead = 10; // Conservative estimate

  const totalEstimate = inputTokens + maxTokens + systemOverhead;

  // Cap at reasonable maximum to prevent over-reservation
  return Math.min(totalEstimate, TPM / 4);
}

/**
 * Retry wrapper with exponential backoff
 * Fixed: Errors are now properly propagated through circuit breaker
 */
async function withRetry<T>(
  label: string,
  fn: () => Promise<T>,
  maxRetry = 5
): Promise<T> {
  for (let attempt = 1; attempt <= maxRetry; attempt++) {
    try {
      return await fn();
    } catch (err: any) {
      const retriable = isRetriable(err);
      logger.warn(`LLM call failed (${label})`, {
        attempt,
        maxRetry,
        code: err?.status || err?.code,
        message: err?.message,
        retriable,
      });

      if (!retriable || attempt === maxRetry) {
        logger.error(`LLM call exhausted retries (${label})`, {
          attempt,
          finalError: err?.message,
        });
        throw err;
      }

      const backoff = Math.min(2500 * Math.pow(2, attempt - 1), 15000);
      logger.debug(`Retrying after backoff`, { attempt, backoffMs: backoff });
      await sleep(backoff);
    }
  }
  // TypeScript satisfaction
  throw new Error("withRetry exhausted unexpectedly");
}

export default {
  /**
   * Non-streaming text generation with rate limiting and circuit breaker
   */
  async generate({
    system = "",
    prompt,
    maxTokens = MAX_TOKENS,
    temperature = TEMPERATURE,
    metadata,
  }: GenArgs) {
    // Estimate tokens for rate limiting (improved estimation)
    const systemText = system || "";
    const combinedText = systemText + prompt;
    const estimatedTokens = estTokens(combinedText, maxTokens);

    logger.info("LLM.generate.start", {
      model: MODEL,
      maxTokens,
      temperature,
      estimatedTokens,
      metadata,
    });

    // Rate limiting: take tokens from buckets
    await reqBucket.take(1);
    await tokBucket.take(estimatedTokens);

    const started = Date.now();

    // Execute through circuit breaker
    const res = await circuitBreaker.execute(async () => {
      return await withRetry("messages.create", async () => {
        return await client.messages.create({
          model: MODEL,
          system: system || undefined,
          messages: [{ role: "user", content: prompt }],
          max_tokens: maxTokens,
          temperature,
        });
      });
    });

    const elapsed = Date.now() - started;
    const text =
      res.content.find((block) => block.type === "text")?.text ?? "";

    // Properly typed usage
    const usage = "usage" in res ? res.usage : undefined;

    logger.info("LLM.generate.end", {
      elapsedMs: elapsed,
      usage,
      textLength: text.length,
      preview: text.slice(0, 100),
    });

    return { text, raw: res, usage };
  },

  /**
   * Streaming generation with proper error handling
   */
  async stream({
    system = "",
    prompt,
    maxTokens = MAX_TOKENS,
    temperature = TEMPERATURE,
    metadata,
    onToken,
  }: StreamArgs) {
    const systemText = system || "";
    const combinedText = systemText + prompt;
    const estimatedTokens = estTokens(combinedText, maxTokens);

    logger.info("LLM.stream.start", {
      model: MODEL,
      maxTokens,
      temperature,
      estimatedTokens,
      metadata,
    });

    await reqBucket.take(1);
    await tokBucket.take(estimatedTokens);

    const started = Date.now();

    // Execute through circuit breaker
    const stream = await circuitBreaker.execute(async () => {
      return await withRetry<MessageStream>("messages.stream", async () => {
        return client.messages.stream({
          model: MODEL,
          system: system || undefined,
          messages: [{ role: "user", content: prompt }],
          max_tokens: maxTokens,
          temperature,
        });
      });
    });

    let fullText = "";

    // Wrap onToken to catch errors
    const safeOnToken = (chunk: string) => {
      try {
        onToken?.(chunk);
      } catch (err) {
        logger.error("Error in onToken callback", {
          error: err instanceof Error ? err.message : String(err),
        });
      }
    };

    stream.on("text", (chunk) => {
      fullText += chunk;
      safeOnToken(chunk);
    });

    // Handle stream errors
    stream.on("error", (err) => {
      logger.error("Stream error occurred", {
        error: err instanceof Error ? err.message : String(err),
      });
    });

    await stream.finalMessage();

    const elapsed = Date.now() - started;
    logger.info("LLM.stream.end", {
      elapsedMs: elapsed,
      textLength: fullText.length,
      preview: fullText.slice(0, 100),
    });

    return { text: fullText };
  },

  /**
   * Get current rate limiter and circuit breaker status
   */
  getStatus() {
    return {
      rateLimits: {
        requests: reqBucket.getStatus(),
        tokens: tokBucket.getStatus(),
      },
      circuitBreaker: circuitBreaker.getState(),
    };
  },
};
