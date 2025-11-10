# Architecture Overview

## System Design

This project implements a robust framework for Claude Code Web environments with three core pillars:

```
┌─────────────────────────────────────────────────────────┐
│                    Meta Agent Layer                     │
│  - Enforces best practices                             │
│  - Plan Mode enforcement                               │
│  - Agent compliance validation                         │
└─────────────────────────────────────────────────────────┘
                           │
          ┌────────────────┼────────────────┐
          │                │                │
          ▼                ▼                ▼
┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│ Atomic Write │  │ Rate Limit   │  │  Glossary    │
│   Pattern    │  │   & Retry    │  │  Management  │
└──────────────┘  └──────────────┘  └──────────────┘
          │                │                │
          └────────────────┼────────────────┘
                           │
                           ▼
              ┌─────────────────────┐
              │  Agent Ecosystem    │
              │  - Data processors  │
              │  - API integrators  │
              │  - File handlers    │
              └─────────────────────┘
```

---

## Components

### 1. Atomic Write Module (`tools/atomic_write.py`)

**Purpose:** Prevent file write/read race conditions

**Pattern:**
```
Create temp file
    ↓
Write content
    ↓
Acquire lock
    ↓
os.rename() (atomic!)
    ↓
Release lock
```

**Key Classes:**
- `AtomicWriter` - Main implementation
- `LockError` - Lock acquisition failures

**Features:**
- File locking with timeout
- Temporary file management
- Atomic rename operation
- Automatic cleanup on failure

### 2. Rate Limit Module (`tools/rate_limit.py`)

**Purpose:** Handle transient failures and rate limits

**Pattern:**
```
Try operation
    ↓
Failed? ────→ No ──→ Return success
    │
    Yes
    ↓
Retry < max? ──→ No ──→ Raise exception
    │
    Yes
    ↓
Wait (exponential backoff)
    ↓
Retry operation
```

**Key Classes:**
- `RateLimitConfig` - Configuration for retry behavior
- `RateLimiter` - Token bucket rate limiter
- `with_retry` - Decorator for automatic retry

**Features:**
- Exponential backoff (2s, 4s, 8s, 16s)
- Configurable retry count
- Jitter to prevent thundering herd
- Retryable exception filtering

### 3. Meta Agent (`agents/meta_agent.py`)

**Purpose:** Orchestrate and enforce best practices

**Responsibilities:**
1. Plan Mode enforcement
2. Agent compliance validation
3. Glossary management
4. Template generation

**Key Classes:**
- `MetaAgent` - Main orchestrator
- `PlanModeContext` - Plan state management
- `PlanStatus` - Approval status enum

**Features:**
- Automatic plan requirement detection
- User approval workflow
- Agent code validation
- Template generation

### 4. Glossary (`prompts/glossary.json`)

**Purpose:** Centralized terminology and patterns

**Structure:**
```json
{
  "core_concepts": { ... },
  "agent_instructions": { ... },
  "common_errors": { ... },
  "file_operations": { ... },
  "retry_patterns": { ... },
  "required_imports": { ... },
  "best_practices": { ... }
}
```

**Languages:** EN, TR (extensible)

---

## Data Flow

### Example: File Write Operation

```
Agent wants to write file
         │
         ▼
Call atomic_write(path, content)
         │
         ▼
AtomicWriter creates temp file
         │
         ▼
Write content to temp
         │
         ▼
Acquire lock (path.lock)
         │
         ▼
os.rename(temp, path) ← ATOMIC!
         │
         ▼
Release lock
         │
         ▼
Success ✅
```

### Example: API Call with Retry

```
Agent makes API call
         │
         ▼
@with_retry decorator wraps function
         │
         ▼
Execute function
         │
         ▼
Exception? ──→ No ──→ Return result ✅
         │
         Yes
         │
         ▼
Retries remaining? ──→ No ──→ Raise exception ❌
         │
         Yes
         │
         ▼
Calculate backoff delay
         │
         ▼
Sleep (2s → 4s → 8s → 16s)
         │
         ▼
Retry function
```

### Example: Pipeline with Plan Mode

```
Agent starts pipeline
         │
         ▼
Call enforce_plan()
         │
         ▼
Meta Agent analyzes operation
         │
         ▼
Requires approval? ──→ No ──→ Proceed ✅
         │
         Yes
         │
         ▼
Present plan to user
         │
         ▼
Wait for user input
         │
         ├──→ Approved ──→ Proceed ✅
         │
         ├──→ Rejected ──→ Abort ❌
         │
         └──→ Modified ──→ Update plan → Wait
```

---

## Design Decisions

### Why Atomic Write?

**Problem:** Concurrent file access causes race conditions:
- Partial writes
- Corrupted data
- Lost updates

**Solution:** Atomic operations at OS level:
- `os.rename()` is atomic on POSIX systems
- Lock files prevent concurrent access
- Temp files isolate in-progress writes

**Alternatives considered:**
- Database transactions (too heavy for files)
- Advisory locks (not cross-platform)
- File versioning (added complexity)

### Why Exponential Backoff?

**Problem:** Fixed delays cause issues:
- Too short → waste resources
- Too long → poor UX
- Thundering herd on service recovery

**Solution:** Exponential backoff with jitter:
- Start small (2s)
- Grow exponentially (4s, 8s, 16s)
- Add jitter to spread load
- Cap at max delay (60s default)

**Alternatives considered:**
- Linear backoff (too slow to adapt)
- Fibonacci backoff (too complex)
- Random backoff (unpredictable)

### Why Plan Mode?

**Problem:** Complex operations without oversight:
- Accidental destructive actions
- No rollback plan
- Hidden dependencies
- Poor visibility

**Solution:** Mandatory planning phase:
- Force explicit steps
- Require user approval
- Identify risks upfront
- Define rollback strategy

**Alternatives considered:**
- Dry-run mode (not sufficient for complex ops)
- Confirmation prompts (too easy to ignore)
- Logging only (reactive, not proactive)

### Why Glossary?

**Problem:** Inconsistent terminology:
- Confusion across agents
- Translation errors
- Pattern drift
- Documentation mismatch

**Solution:** Single source of truth:
- Centralized definitions
- Multilingual support
- Embedded patterns
- Versioned terminology

**Alternatives considered:**
- Inline comments (scattered)
- Wiki documentation (stale)
- Code conventions (implicit)

---

## Scalability

### Horizontal Scaling

The architecture supports multiple agents:

```
┌─────────┐  ┌─────────┐  ┌─────────┐
│ Agent 1 │  │ Agent 2 │  │ Agent N │
└────┬────┘  └────┬────┘  └────┬────┘
     │            │            │
     └────────────┼────────────┘
                  │
                  ▼
         ┌────────────────┐
         │  Shared Utils  │
         │  - Atomic      │
         │  - Rate Limit  │
         │  - Glossary    │
         └────────────────┘
```

**Benefits:**
- No central bottleneck
- Independent agent execution
- Shared best practices
- Consistent behavior

### Vertical Scaling

Each component is configurable:

```python
# Increase lock timeout
writer = AtomicWriter(lock_timeout=60)

# Increase retry count
config = RateLimitConfig(max_retries=10, base_delay=1.0)

# Custom rate limits
limiter = RateLimiter(rate=100, per=1.0)
```

---

## Security

### File Operations

- ✅ Atomic writes prevent partial reads
- ✅ Lock files prevent race conditions
- ✅ Temp files use secure random names
- ✅ Proper permissions on lock files
- ✅ Cleanup on failure

### API Operations

- ✅ Retry only on safe operations (GET, idempotent)
- ✅ Don't retry authentication failures
- ✅ Respect rate limits
- ✅ Timeout protection
- ✅ Error logging for security audit

### Plan Mode

- ✅ User approval for destructive operations
- ✅ Clear visibility into planned actions
- ✅ Rollback plans documented
- ✅ Risk identification
- ✅ Dependency mapping

---

## Error Handling

### Hierarchy

```
Operation Error
    │
    ├─→ Retryable (ConnectionError, TimeoutError)
    │   └─→ Retry with backoff
    │
    ├─→ Non-retryable (AuthenticationError, PermissionError)
    │   └─→ Fail immediately
    │
    └─→ Partial failure
        └─→ Rollback + Report
```

### Recovery Strategies

| Error Type | Strategy | Example |
|------------|----------|---------|
| Network timeout | Retry with backoff | API calls |
| Rate limit | Retry with exponential delay | API throttling |
| Lock timeout | Fail with clear message | Concurrent writes |
| File not found | Create parent dirs | New file writes |
| Partial write | Rollback (temp file) | Disk full |
| Auth failure | Fail immediately | Invalid credentials |

---

## Performance

### Atomic Write

- **Overhead:** ~10-20ms per operation
- **Bottleneck:** Disk I/O
- **Optimization:** Batch operations when possible

### Rate Limit

- **Overhead:** Minimal (in-memory state)
- **Bottleneck:** Sleep delays
- **Optimization:** Adjust retry count vs delay

### Plan Mode

- **Overhead:** User approval time
- **Bottleneck:** Human in the loop
- **Optimization:** Cache approved patterns

---

## Testing Strategy

### Unit Tests

```python
# Atomic write
def test_atomic_write():
    atomic_write('/tmp/test.txt', 'data')
    assert atomic_read('/tmp/test.txt') == 'data'

# Rate limit
def test_retry():
    call_count = 0
    @with_retry(max_retries=3, base_delay=0.1)
    def flaky():
        nonlocal call_count
        call_count += 1
        if call_count < 3:
            raise ConnectionError()
        return "success"

    result = flaky()
    assert result == "success"
    assert call_count == 3
```

### Integration Tests

```python
# End-to-end pipeline
def test_pipeline():
    plan = enforce_plan(
        operation_type="test",
        description="Test pipeline",
        steps=["Step 1", "Step 2"]
    )

    # Simulate approval
    plan.status = PlanStatus.APPROVED

    # Execute with atomic writes and retries
    @with_retry()
    def fetch():
        return {"data": "test"}

    data = fetch()
    atomic_write('/tmp/result.json', json.dumps(data))

    result = json.loads(atomic_read('/tmp/result.json'))
    assert result["data"] == "test"
```

---

## Future Enhancements

### Planned Features

1. **Distributed Locking**
   - Redis-based locks for multi-node setups
   - Lease-based expiration
   - Heartbeat monitoring

2. **Advanced Rate Limiting**
   - Per-endpoint rate limits
   - Shared rate limit pools
   - Circuit breaker pattern

3. **Plan Templates**
   - Pre-approved plan templates
   - Conditional approval rules
   - Automated rollback triggers

4. **Metrics & Monitoring**
   - Lock contention tracking
   - Retry statistics
   - Plan approval latency
   - Error rate monitoring

5. **Additional Languages**
   - Extend glossary (ES, FR, DE, etc.)
   - Auto-translation support
   - Language detection

---

## Conclusion

This architecture provides:

- ✅ **Safety** - Atomic operations, locks, retries
- ✅ **Reliability** - Exponential backoff, error handling
- ✅ **Transparency** - Plan Mode, clear errors
- ✅ **Consistency** - Glossary, templates
- ✅ **Scalability** - Multiple agents, configurable limits

**Core principle:** Make the right thing easy, and the wrong thing hard.
