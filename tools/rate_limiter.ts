// tools/rate_limiter.ts
type BucketCfg = { capacity: number; refillPerSec: number; };
export class TokenBucket {
  private tokens: number;
  private lastRefill: number;
  constructor(private cfg: BucketCfg) {
    this.tokens = cfg.capacity;
    this.lastRefill = Date.now();
  }
  private refill() {
    const now = Date.now();
    const elapsed = (now - this.lastRefill) / 1000;
    const add = elapsed * this.cfg.refillPerSec;
    this.tokens = Math.min(this.cfg.capacity, this.tokens + add);
    this.lastRefill = now;
  }
  async remove(cost: number) {
    this.refill();
    while (this.tokens < cost) {
      const waitMs = Math.ceil(((cost - this.tokens) / this.cfg.refillPerSec) * 1000);
      await new Promise(r => setTimeout(r, Math.min(waitMs, 1000)));
      this.refill();
    }
    this.tokens -= cost;
  }
}
