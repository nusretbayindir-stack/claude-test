# Token Bucket Rate Limiter

A TypeScript implementation of the token bucket algorithm for rate limiting.

## Overview

The token bucket algorithm is a common approach for rate limiting that allows for burst traffic while maintaining a long-term average rate. This implementation provides a simple, async-friendly API for controlling request rates.

## Implementation

**File:** `tools/rate_limiter.ts`

### Key Features

- **Capacity-based bursting**: Allows burst requests up to the bucket capacity
- **Configurable refill rate**: Control sustained request rate independently from burst capacity
- **Async/await support**: Automatically waits when tokens are insufficient
- **Fractional tokens**: Supports non-integer token costs and refill rates
- **Time-accurate refilling**: Uses precise time tracking for token replenishment

### Algorithm Details

1. **Initialization**: Bucket starts with full capacity
2. **Token Refill**: Tokens are added at a constant rate (`refillPerSec`)
3. **Token Cap**: Total tokens never exceed `capacity`
4. **Consumption**: When tokens are insufficient, the operation waits until enough tokens accumulate
5. **Wait Strategy**: Waits in increments up to 1000ms to balance responsiveness with efficiency

## Usage

```typescript
import { TokenBucket } from './tools/rate_limiter';

// Create a bucket with 10 token capacity, refilling at 2 tokens/second
const bucket = new TokenBucket({ capacity: 10, refillPerSec: 2 });

// Consume tokens (waits automatically if insufficient)
await bucket.remove(1);  // Single request
await bucket.remove(5);  // Larger request

// Burst scenario
for (let i = 0; i < 10; i++) {
  await bucket.remove(1);  // First 10 execute immediately
}
await bucket.remove(1);  // This will wait ~500ms for refill
```

## Common Patterns

### API Rate Limiting (10 req/sec)
```typescript
const limiter = new TokenBucket({ capacity: 10, refillPerSec: 10 });
await limiter.remove(1);  // Before each API call
```

### Burst Allowance with Sustained Rate
```typescript
// Allow burst of 100 requests, but sustain only 10/sec
const limiter = new TokenBucket({ capacity: 100, refillPerSec: 10 });
```

### Variable Cost Operations
```typescript
const limiter = new TokenBucket({ capacity: 100, refillPerSec: 20 });

await limiter.remove(10);  // Large operation
await limiter.remove(1);   // Small operation
await limiter.remove(5);   // Medium operation
```

## Testing

The implementation includes comprehensive tests covering:

### Test Categories

1. **Initialization**: Verifies bucket starts with full capacity
2. **Token Consumption**: Tests various consumption patterns and costs
3. **Token Refill**: Validates refill mechanics and capacity capping
4. **Concurrent Requests**: Ensures thread-safe behavior
5. **Edge Cases**: Handles extreme configurations and scenarios
6. **Time-based Behavior**: Validates accurate time tracking
7. **Configuration Validation**: Tests various parameter combinations
8. **Real-world Scenarios**: Simulates practical use cases

### Running Tests

```bash
# Install dependencies
npm install

# Run all tests
npm test

# Run tests in watch mode
npm run test:watch

# Run tests with coverage
npm run test:coverage
```

### Test Coverage

The test suite includes 27 comprehensive test cases covering:

- ✅ Initialization with various capacities
- ✅ Token consumption (whole and fractional)
- ✅ Waiting behavior when tokens insufficient
- ✅ Token refill mechanics
- ✅ Capacity capping during refill
- ✅ Fractional refill rates
- ✅ Concurrent request handling
- ✅ Edge cases (very small/large rates)
- ✅ Time tracking across operations
- ✅ Real-world API rate limiting scenarios
- ✅ Burst allowance patterns
- ✅ Variable cost operations

### Sample Test Output

```
✓ tests/rate_limiter.test.ts (27 tests) 20ms
  ✓ TokenBucket (27 tests)
    ✓ Initialization (2 tests)
    ✓ Token Consumption (5 tests)
    ✓ Token Refill (4 tests)
    ✓ Concurrent Requests (2 tests)
    ✓ Edge Cases (4 tests)
    ✓ Time-based Behavior (3 tests)
    ✓ Configuration Validation (4 tests)
    ✓ Real-world Scenarios (3 tests)

Test Files  1 passed (1)
     Tests  27 passed (27)
```

## Configuration

### BucketCfg Interface

```typescript
type BucketCfg = {
  capacity: number;      // Maximum tokens in bucket
  refillPerSec: number;  // Tokens added per second
};
```

### Parameters

- **capacity**: Maximum number of tokens the bucket can hold
  - Determines maximum burst size
  - Should be >= expected burst requests

- **refillPerSec**: Rate at which tokens are added
  - Determines sustained request rate
  - Can be fractional (e.g., 0.5 for one token every 2 seconds)

## Implementation Notes

### Design Decisions

1. **Lazy Refill**: Tokens are calculated on-demand rather than using a timer
2. **Incremental Waiting**: Waits in max 1000ms chunks for better responsiveness
3. **Floating Point Support**: Allows precise rate control with fractional values
4. **No Token Debt**: Bucket cannot go negative; requests wait for sufficient tokens

### Performance Characteristics

- **Time Complexity**: O(1) for refill calculation
- **Space Complexity**: O(1) - only tracks current tokens and last refill time
- **Wait Behavior**: Linear relationship between token deficit and wait time

## License

MIT
