/**
 * TokenBucket - A simple token bucket rate limiter implementation
 *
 * The token bucket algorithm allows for bursts while maintaining average rate limits.
 * Tokens are added at a constant rate and consumed when operations are performed.
 */
export class TokenBucket {
  private capacity: number;
  private tokens: number;
  private refillPerSec: number;
  private lastRefill: number;

  constructor(config: { capacity: number; refillPerSec: number }) {
    this.capacity = config.capacity;
    this.tokens = config.capacity; // Start with full bucket
    this.refillPerSec = config.refillPerSec;
    this.lastRefill = Date.now();
  }

  /**
   * Refills the bucket based on time elapsed since last refill
   */
  private refill(): void {
    const now = Date.now();
    const elapsedSec = (now - this.lastRefill) / 1000;
    const tokensToAdd = elapsedSec * this.refillPerSec;

    this.tokens = Math.min(this.capacity, this.tokens + tokensToAdd);
    this.lastRefill = now;
  }

  /**
   * Attempts to remove tokens from the bucket
   * Waits if not enough tokens are available
   *
   * @param count - Number of tokens to remove
   */
  async remove(count: number): Promise<void> {
    if (count > this.capacity) {
      throw new Error(`Requested ${count} tokens exceeds bucket capacity ${this.capacity}`);
    }

    while (true) {
      this.refill();

      if (this.tokens >= count) {
        this.tokens -= count;
        return;
      }

      // Calculate wait time needed to accumulate required tokens
      const deficit = count - this.tokens;
      const waitMs = Math.ceil((deficit / this.refillPerSec) * 1000);

      // Wait a bit longer to ensure we have enough tokens
      await new Promise(resolve => setTimeout(resolve, waitMs + 10));
    }
  }

  /**
   * Returns current token count (for monitoring)
   */
  getTokens(): number {
    this.refill();
    return this.tokens;
  }

  /**
   * Returns bucket capacity
   */
  getCapacity(): number {
    return this.capacity;
  }
}
