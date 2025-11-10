// tools/rate_limiter.ts
import { logger } from "./logger";

interface TokenBucketConfig {
  capacity: number;
  refillPerSec: number;
}

export class TokenBucket {
  private capacity: number;
  private refillPerSec: number;
  private tokens: number;
  private lastRefill: number;
  private waitQueue: Array<{
    tokens: number;
    resolve: () => void;
    reject: (err: Error) => void;
  }> = [];
  private processing = false;

  constructor({ capacity, refillPerSec }: TokenBucketConfig) {
    this.capacity = capacity;
    this.refillPerSec = refillPerSec;
    this.tokens = capacity;
    this.lastRefill = Date.now();
  }

  private refill() {
    const now = Date.now();
    const elapsed = (now - this.lastRefill) / 1000;
    const tokensToAdd = elapsed * this.refillPerSec;

    this.tokens = Math.min(this.capacity, this.tokens + tokensToAdd);
    this.lastRefill = now;
  }

  async take(tokens: number): Promise<void> {
    if (tokens > this.capacity) {
      throw new Error(
        `Requested ${tokens} tokens exceeds bucket capacity ${this.capacity}`
      );
    }

    return new Promise<void>((resolve, reject) => {
      this.waitQueue.push({ tokens, resolve, reject });
      this.processQueue();
    });
  }

  private processQueue() {
    if (this.processing) return;
    this.processing = true;

    const process = () => {
      this.refill();

      while (this.waitQueue.length > 0) {
        const next = this.waitQueue[0];
        if (this.tokens >= next.tokens) {
          this.tokens -= next.tokens;
          this.waitQueue.shift();
          next.resolve();
        } else {
          // Calculate wait time for next refill
          const needed = next.tokens - this.tokens;
          const waitMs = Math.ceil((needed / this.refillPerSec) * 1000);

          logger.debug("TokenBucket: waiting for tokens", {
            needed,
            available: this.tokens,
            waitMs,
          });

          setTimeout(process, waitMs);
          return;
        }
      }

      this.processing = false;
    };

    process();
  }

  // For monitoring
  getStatus() {
    this.refill();
    return {
      tokens: this.tokens,
      capacity: this.capacity,
      refillPerSec: this.refillPerSec,
      queueLength: this.waitQueue.length,
    };
  }
}
