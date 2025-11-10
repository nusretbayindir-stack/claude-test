# Claude Test - LLM Rate Limiter

A TypeScript implementation of an LLM tool with built-in rate limiting using the token bucket algorithm.

## Features

- **Token Bucket Rate Limiter**: Implements a robust token bucket algorithm for rate limiting
- **Dual Rate Limiting**: Supports both RPM (Requests Per Minute) and TPM (Tokens Per Minute) limits
- **Automatic Retry**: Exponential backoff retry mechanism for failed API calls
- **Structured Logging**: Built-in logger with multiple log levels
- **Type Safety**: Full TypeScript implementation with strict type checking

## Project Structure

```
.
├── tools/
│   ├── llm.tool.ts        # Main LLM tool with rate limiting
│   ├── rate_limiter.ts    # TokenBucket implementation
│   └── logger.ts          # Structured logger
├── package.json
├── tsconfig.json
└── .env.example
```

## Installation

```bash
npm install
```

## Configuration

Copy `.env.example` to `.env` and configure:

```bash
cp .env.example .env
```

### Environment Variables

- `CLAUDE_API_KEY`: Your Anthropic API key (required)
- `ANTHROPIC_MODEL`: Model to use (default: claude-3-5-sonnet-20241022)
- `LLM_MAX_TOKENS`: Maximum tokens per response (default: 800)
- `LLM_TEMPERATURE`: Temperature for generation (default: 0.2)
- `LLM_RATE_LIMIT_RPM`: Requests per minute limit (default: 60)
- `LLM_RATE_LIMIT_TPM`: Tokens per minute limit (default: 180000)
- `LOG_LEVEL`: Logging level - DEBUG, INFO, WARN, ERROR (default: INFO)

## Usage

```typescript
import llm from "./tools/llm.tool";

// Basic usage
const result = await llm.generate({
  prompt: "What is the capital of France?",
});

console.log(result.text);

// With system prompt and custom parameters
const result = await llm.generate({
  system: "You are a helpful assistant.",
  prompt: "Explain quantum computing in simple terms",
  maxTokens: 500,
  temperature: 0.7,
  metadata: { requestId: "req-123" }
});

console.log(result.text);
```

## Rate Limiting

The implementation uses two separate token buckets:

1. **Request Bucket (RPM)**: Limits the number of requests per minute
2. **Token Bucket (TPM)**: Limits the total tokens consumed per minute

The token estimation is approximate, using ~4 tokens per word heuristic plus max_tokens.

### How Token Bucket Works

- Starts with a full bucket of tokens
- Tokens are refilled at a constant rate (refillPerSec)
- Each request consumes tokens
- If not enough tokens are available, the request waits until tokens are refilled

## Retry Logic

The tool automatically retries failed requests with exponential backoff:

- Retries on HTTP errors: 408, 429, 500, 502, 503, 504
- Maximum 5 retry attempts
- Backoff: 2s, 4s, 8s, 15s (capped at 15s)
- Logs all retry attempts

## Build

```bash
npm run build
```

## License

MIT
