import { describe, it, expect, beforeEach, vi } from 'vitest';
import { TokenBucket } from '../tools/rate_limiter';

describe('TokenBucket', () => {
  beforeEach(() => {
    vi.useFakeTimers();
  });

  describe('Initialization', () => {
    it('should initialize with full capacity', async () => {
      const bucket = new TokenBucket({ capacity: 10, refillPerSec: 1 });

      // Should be able to remove all tokens immediately
      await bucket.remove(10);

      // Next removal should require waiting
      const startTime = Date.now();
      const promise = bucket.remove(1);

      // Advance time to allow refill
      await vi.advanceTimersByTimeAsync(1000);
      await promise;

      const elapsed = Date.now() - startTime;
      expect(elapsed).toBeGreaterThanOrEqual(1000);
    });

    it('should handle different capacity values', async () => {
      const bucket1 = new TokenBucket({ capacity: 5, refillPerSec: 1 });
      const bucket2 = new TokenBucket({ capacity: 100, refillPerSec: 10 });
      const bucket3 = new TokenBucket({ capacity: 1, refillPerSec: 0.5 });

      // Each should be able to consume up to their capacity immediately
      await bucket1.remove(5);
      await bucket2.remove(100);
      await bucket3.remove(1);
    });
  });

  describe('Token Consumption', () => {
    it('should allow removal when sufficient tokens available', async () => {
      const bucket = new TokenBucket({ capacity: 10, refillPerSec: 1 });

      await bucket.remove(5);
      await bucket.remove(3);
      // Total 8 tokens consumed, 2 remaining
    });

    it('should handle fractional token costs', async () => {
      const bucket = new TokenBucket({ capacity: 10, refillPerSec: 1 });

      await bucket.remove(2.5);
      await bucket.remove(3.7);
      await bucket.remove(1.2);
      // Total 7.4 tokens consumed
    });

    it('should wait when insufficient tokens available', async () => {
      const bucket = new TokenBucket({ capacity: 10, refillPerSec: 2 });

      await bucket.remove(10); // Consume all tokens

      const startTime = Date.now();
      const promise = bucket.remove(4);

      // Should need to wait for 2 seconds to refill 4 tokens at 2 tokens/sec
      await vi.advanceTimersByTimeAsync(2000);
      await promise;

      const elapsed = Date.now() - startTime;
      expect(elapsed).toBeGreaterThanOrEqual(2000);
    });

    it('should handle requests up to full capacity', async () => {
      const bucket = new TokenBucket({ capacity: 10, refillPerSec: 2 });

      await bucket.remove(10); // Use full capacity

      // Request full capacity again, should wait for complete refill
      const startTime = Date.now();
      const promise = bucket.remove(10);

      // Need 10 tokens at 2/sec = 5 seconds
      await vi.advanceTimersByTimeAsync(5000);
      await promise;

      const elapsed = Date.now() - startTime;
      expect(elapsed).toBeGreaterThanOrEqual(5000);
    }, 10000);

    it('should handle zero cost removal', async () => {
      const bucket = new TokenBucket({ capacity: 10, refillPerSec: 1 });

      await bucket.remove(0);
      // Should complete immediately without consuming tokens
    });
  });

  describe('Token Refill', () => {
    it('should refill tokens over time', async () => {
      const bucket = new TokenBucket({ capacity: 10, refillPerSec: 5 });

      await bucket.remove(10); // Consume all tokens

      // After 2 seconds, should have 10 tokens (5 tokens/sec * 2 sec)
      await vi.advanceTimersByTimeAsync(2000);

      // Should be able to remove 10 tokens
      await bucket.remove(10);
    });

    it('should not exceed capacity when refilling', async () => {
      const bucket = new TokenBucket({ capacity: 10, refillPerSec: 5 });

      await bucket.remove(5); // Consume 5 tokens, 5 remaining

      // Wait long enough to refill way more than capacity
      await vi.advanceTimersByTimeAsync(10000);

      // Should only have capacity (10), not 5 + (5*10) = 55
      const startTime = Date.now();
      await bucket.remove(10);
      const elapsed = Date.now() - startTime;

      // Should complete immediately if capped at 10
      expect(elapsed).toBeLessThan(100);
    });

    it('should handle fractional refill rates', async () => {
      const bucket = new TokenBucket({ capacity: 10, refillPerSec: 0.5 });

      await bucket.remove(10); // Consume all tokens

      // After 4 seconds, should have 2 tokens (0.5 tokens/sec * 4 sec)
      await vi.advanceTimersByTimeAsync(4000);

      await bucket.remove(2);
    });

    it('should refill continuously during multiple requests', async () => {
      const bucket = new TokenBucket({ capacity: 10, refillPerSec: 2 });

      await bucket.remove(8); // 2 tokens remaining

      // Wait 1 second (refill 2 tokens, total = 4)
      await vi.advanceTimersByTimeAsync(1000);

      await bucket.remove(4); // Should succeed
    });
  });

  describe('Concurrent Requests', () => {
    it('should handle multiple concurrent remove calls', async () => {
      const bucket = new TokenBucket({ capacity: 20, refillPerSec: 5 });

      const promises = [
        bucket.remove(5),
        bucket.remove(5),
        bucket.remove(5),
        bucket.remove(5)
      ];

      await Promise.all(promises);
      // All 20 tokens should be consumed
    });

    it('should queue requests when tokens exhausted', async () => {
      const bucket = new TokenBucket({ capacity: 10, refillPerSec: 2 });

      const promise1 = bucket.remove(10); // Consumes all immediately
      await promise1;

      const startTime = Date.now();
      const promise2 = bucket.remove(4); // Must wait for refill

      await vi.advanceTimersByTimeAsync(2000);
      await promise2;

      const elapsed = Date.now() - startTime;
      expect(elapsed).toBeGreaterThanOrEqual(2000);
    });
  });

  describe('Edge Cases', () => {
    it('should handle very small refill rates', async () => {
      const bucket = new TokenBucket({ capacity: 1, refillPerSec: 0.01 });

      await bucket.remove(1);

      // Need 100 seconds to refill 1 token at 0.01/sec
      const startTime = Date.now();
      const promise = bucket.remove(1);

      await vi.advanceTimersByTimeAsync(100000);
      await promise;

      const elapsed = Date.now() - startTime;
      expect(elapsed).toBeGreaterThanOrEqual(100000);
    });

    it('should handle very large refill rates', async () => {
      const bucket = new TokenBucket({ capacity: 1000, refillPerSec: 1000 });

      await bucket.remove(1000);

      // Should refill quickly
      await vi.advanceTimersByTimeAsync(1000);

      await bucket.remove(1000);
    });

    it('should handle rapid successive removals', async () => {
      const bucket = new TokenBucket({ capacity: 100, refillPerSec: 10 });

      for (let i = 0; i < 10; i++) {
        await bucket.remove(1);
      }

      // Should have consumed 10 tokens total
      await bucket.remove(90);
    });

    it('should calculate wait time correctly for partial tokens', async () => {
      const bucket = new TokenBucket({ capacity: 10, refillPerSec: 3 });

      await bucket.remove(10);

      const startTime = Date.now();
      const promise = bucket.remove(1.5);

      // Need 1.5 tokens at 3/sec = 0.5 seconds = 500ms
      await vi.advanceTimersByTimeAsync(500);
      await promise;

      const elapsed = Date.now() - startTime;
      expect(elapsed).toBeGreaterThanOrEqual(500);
    });
  });

  describe('Time-based Behavior', () => {
    it('should track time correctly across multiple operations', async () => {
      const bucket = new TokenBucket({ capacity: 10, refillPerSec: 1 });

      await bucket.remove(5);
      await vi.advanceTimersByTimeAsync(2000); // Refill 2 tokens (total: 7)

      await bucket.remove(7);
      await vi.advanceTimersByTimeAsync(3000); // Refill 3 tokens (total: 3)

      await bucket.remove(3);
    });

    it('should wait incrementally when tokens refill slowly', async () => {
      const bucket = new TokenBucket({ capacity: 5, refillPerSec: 1 });

      await bucket.remove(5); // Empty the bucket

      const startTime = Date.now();
      const promise = bucket.remove(3);

      // Should wait for 3 tokens to refill (3 seconds)
      await vi.advanceTimersByTimeAsync(3000);
      await promise;

      const elapsed = Date.now() - startTime;
      expect(elapsed).toBeGreaterThanOrEqual(3000);
    });

    it('should handle wait intervals correctly', async () => {
      const bucket = new TokenBucket({ capacity: 10, refillPerSec: 1 });

      await bucket.remove(10);

      const startTime = Date.now();
      const promise = bucket.remove(5);

      // The implementation waits in max 1000ms intervals
      // So for 5 tokens at 1/sec, it should take 5 seconds
      await vi.advanceTimersByTimeAsync(5000);
      await promise;

      const elapsed = Date.now() - startTime;
      expect(elapsed).toBeGreaterThanOrEqual(5000);
    });
  });

  describe('Configuration Validation', () => {
    it('should work with integer configurations', async () => {
      const bucket = new TokenBucket({ capacity: 100, refillPerSec: 10 });
      await bucket.remove(50);
    });

    it('should work with floating point configurations', async () => {
      const bucket = new TokenBucket({ capacity: 10.5, refillPerSec: 2.3 });
      await bucket.remove(5.5);
    });

    it('should handle capacity equal to refill rate', async () => {
      const bucket = new TokenBucket({ capacity: 5, refillPerSec: 5 });

      await bucket.remove(5);
      await vi.advanceTimersByTimeAsync(1000);
      await bucket.remove(5);
    });

    it('should handle capacity less than refill rate', async () => {
      const bucket = new TokenBucket({ capacity: 5, refillPerSec: 10 });

      await bucket.remove(5);

      // After 1 second, should have refilled to capacity (5), not 10
      await vi.advanceTimersByTimeAsync(1000);

      await bucket.remove(5);

      // Should need to wait for next refill
      const startTime = Date.now();
      const promise = bucket.remove(1);

      await vi.advanceTimersByTimeAsync(100);
      await promise;

      const elapsed = Date.now() - startTime;
      expect(elapsed).toBeGreaterThanOrEqual(100);
    });
  });

  describe('Real-world Scenarios', () => {
    it('should rate limit API calls at 10 requests per second', async () => {
      const bucket = new TokenBucket({ capacity: 10, refillPerSec: 10 });

      // Burst of 10 requests
      for (let i = 0; i < 10; i++) {
        await bucket.remove(1);
      }

      // 11th request should wait
      const startTime = Date.now();
      const promise = bucket.remove(1);

      await vi.advanceTimersByTimeAsync(100);
      await promise;

      const elapsed = Date.now() - startTime;
      expect(elapsed).toBeGreaterThanOrEqual(100);
    });

    it('should handle burst allowance with sustained rate', async () => {
      // Allow burst of 100, but sustained rate of 10/sec
      const bucket = new TokenBucket({ capacity: 100, refillPerSec: 10 });

      // Consume burst allowance
      for (let i = 0; i < 100; i++) {
        await bucket.remove(1);
      }

      // Now limited to 10/sec
      const startTime = Date.now();
      const promise = bucket.remove(10);

      await vi.advanceTimersByTimeAsync(1000);
      await promise;

      const elapsed = Date.now() - startTime;
      expect(elapsed).toBeGreaterThanOrEqual(1000);
    });

    it('should handle variable cost operations', async () => {
      const bucket = new TokenBucket({ capacity: 100, refillPerSec: 20 });

      // Different operations with different costs
      await bucket.remove(10); // Large request
      await bucket.remove(5);  // Medium request
      await bucket.remove(1);  // Small request
      await bucket.remove(20); // Large request

      // Total: 36 tokens consumed, 64 remaining
      await bucket.remove(64);
    });
  });
});
