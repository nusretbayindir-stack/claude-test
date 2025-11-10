# Quick Reference Guide

**Fast lookup for common patterns and operations**

---

## 🚀 Imports

```python
# Required for all agents
from tools.atomic_write import atomic_write, atomic_read
from tools.rate_limit import with_retry, RateLimitConfig
from agents.meta_agent import enforce_plan, PlanStatus
```

---

## 📝 File Operations

### Write File (Atomic)

```python
# Simple write
atomic_write('/path/to/file.txt', 'content')

# JSON write
import json
data = {"key": "value"}
atomic_write('/path/to/file.json', json.dumps(data, indent=2))

# Binary write
atomic_write('/path/to/file.bin', binary_data, encoding=None)
```

### Read File (Safe)

```python
# Simple read
content = atomic_read('/path/to/file.txt')

# JSON read
import json
data = json.loads(atomic_read('/path/to/file.json'))

# Binary read
binary_data = atomic_read('/path/to/file.bin', encoding=None)
```

---

## 🔄 Retry Patterns

### Decorator (Recommended)

```python
@with_retry(max_retries=4, base_delay=2.0)
def api_call():
    response = requests.get('https://api.example.com/data')
    return response.json()

# Delays: 2s, 4s, 8s, 16s
```

### Function Call

```python
from tools.rate_limit import retry_on_rate_limit

result = retry_on_rate_limit(
    lambda: requests.get('https://api.example.com').json(),
    max_retries=4,
    base_delay=2.0
)
```

### Config Object

```python
config = RateLimitConfig(
    max_retries=5,
    base_delay=1.0,
    max_delay=30.0
)

result = config.execute(lambda: expensive_operation())
```

### Custom Exceptions

```python
@with_retry(
    max_retries=4,
    base_delay=2.0,
    retryable_exceptions=(ConnectionError, TimeoutError, CustomError)
)
def custom_call():
    # Your code
    pass
```

### Retry Callback

```python
def on_retry(attempt, exception):
    print(f"Retry {attempt}: {exception}")

@with_retry(max_retries=4, on_retry=on_retry)
def monitored_call():
    # Your code
    pass
```

---

## 🎯 Rate Limiting

### Token Bucket

```python
from tools.rate_limit import RateLimiter

# 10 calls per second
limiter = RateLimiter(rate=10, per=1.0)

for i in range(100):
    with limiter:
        api_call()  # Automatically throttled
```

---

## 📋 Plan Mode

### Basic Plan

```python
plan = enforce_plan(
    operation_type="pipeline",
    description="Process data",
    steps=["Load", "Transform", "Save"]
)

if plan.status == PlanStatus.APPROVED:
    execute()
```

### Full Plan

```python
plan = enforce_plan(
    operation_type="deployment",
    description="Deploy to production",
    steps=[
        "Build Docker image",
        "Run tests",
        "Push to registry",
        "Update Kubernetes",
        "Verify health checks"
    ]
)

if plan.status == PlanStatus.APPROVED:
    for step in plan.steps:
        execute_step(step)
elif plan.status == PlanStatus.REJECTED:
    print(f"Rejected: {plan.user_feedback}")
```

---

## 🌍 Glossary

### Load Glossary

```python
from agents.meta_agent import MetaAgent

meta = MetaAgent()

# Get English instruction
instruction = meta.get_instruction("atomic_write_template", language="en")

# Get Turkish instruction
instruction_tr = meta.get_instruction("atomic_write_template", language="tr")
```

### Read Glossary Directly

```python
import json
from tools.atomic_write import atomic_read

glossary = json.loads(atomic_read('/path/to/prompts/glossary.json'))

# Get concept
concept = glossary["core_concepts"]["atomic_write"]
print(concept["en"])  # "atomic write"
print(concept["tr"])  # "atomik yazma"
```

---

## ✅ Validation

### Validate Agent

```python
from agents.meta_agent import validate_agent

with open('agents/my_agent.py', 'r') as f:
    code = f.read()

report = validate_agent(code)

if not report["compliant"]:
    print("Errors:", report["errors"])
    print("Warnings:", report["warnings"])
    print("Suggestions:", report["suggestions"])
```

---

## 🏗️ Generate Agent Template

```python
from agents.meta_agent import MetaAgent

meta = MetaAgent()

# Generate template
template = meta.generate_agent_template("data_processor", language="en")

# Save
atomic_write('agents/data_processor.py', template)
```

---

## 📊 Common Patterns

### Pattern: Safe JSON Update

```python
import json
from tools.atomic_write import atomic_read, atomic_write

# Read
data = json.loads(atomic_read('/data/config.json'))

# Modify
data['updated_at'] = datetime.now().isoformat()
data['version'] += 1

# Write
atomic_write('/data/config.json', json.dumps(data, indent=2))
```

### Pattern: Retry API with Fallback

```python
@with_retry(max_retries=4, base_delay=2.0)
def fetch_from_primary():
    return requests.get('https://primary-api.com/data').json()

@with_retry(max_retries=4, base_delay=2.0)
def fetch_from_secondary():
    return requests.get('https://backup-api.com/data').json()

try:
    data = fetch_from_primary()
except Exception:
    data = fetch_from_secondary()
```

### Pattern: Batch Process with Rate Limit

```python
from tools.rate_limit import RateLimiter

limiter = RateLimiter(rate=10, per=1.0)  # 10/sec

for item in large_dataset:
    with limiter:
        @with_retry(max_retries=4, base_delay=2.0)
        def process():
            api_process(item)

        process()
```

### Pattern: Pipeline with Checkpoints

```python
plan = enforce_plan(
    operation_type="pipeline",
    description="Multi-stage pipeline",
    steps=["Extract", "Transform", "Load", "Verify"]
)

if plan.status != PlanStatus.APPROVED:
    exit(1)

checkpoints = {}

# Stage 1: Extract
@with_retry(max_retries=4, base_delay=2.0)
def extract():
    return db.query("SELECT * FROM source")

data = extract()
atomic_write('/tmp/checkpoint_extract.json', json.dumps(data))
checkpoints['extract'] = True

# Stage 2: Transform
transformed = transform(data)
atomic_write('/tmp/checkpoint_transform.json', json.dumps(transformed))
checkpoints['transform'] = True

# Stage 3: Load
@with_retry(max_retries=4, base_delay=2.0)
def load():
    db.insert("target", transformed)

load()
checkpoints['load'] = True

# Stage 4: Verify
assert verify(), "Verification failed"
checkpoints['verify'] = True

print("Pipeline completed:", checkpoints)
```

---

## 🔧 Configuration

### Atomic Write Config

```python
from tools.atomic_write import AtomicWriter

# Custom lock timeout
writer = AtomicWriter(lock_timeout=60)  # 60 seconds

writer.write('/path/to/file.txt', 'content')
```

### Rate Limit Config

```python
config = RateLimitConfig(
    max_retries=4,      # Number of retries
    base_delay=2.0,     # Base delay in seconds
    max_delay=60.0,     # Max delay cap
    exponential_base=2.0,  # Exponential factor
    jitter=True         # Add random jitter
)
```

---

## 🐛 Error Handling

### Handle Lock Error

```python
from tools.atomic_write import atomic_write, LockError

try:
    atomic_write('/path/to/file.txt', 'content')
except LockError as e:
    print(f"Could not acquire lock: {e}")
    # Retry later or use different approach
```

### Handle Retry Exhaustion

```python
from tools.rate_limit import with_retry

@with_retry(max_retries=4, base_delay=2.0)
def flaky_api():
    response = requests.get('https://api.example.com/data')
    response.raise_for_status()
    return response.json()

try:
    data = flaky_api()
except Exception as e:
    print(f"Failed after retries: {e}")
    # Fallback logic
```

---

## 📱 Git Operations

### Push with Retry

```python
import subprocess

@with_retry(max_retries=4, base_delay=2.0)
def git_push():
    subprocess.run(
        ['git', 'push', '-u', 'origin', 'claude/my-branch'],
        check=True,
        capture_output=True,
        text=True
    )

try:
    git_push()
except Exception as e:
    print(f"Push failed: {e}")
```

### Fetch with Retry

```python
@with_retry(max_retries=4, base_delay=2.0)
def git_fetch():
    subprocess.run(
        ['git', 'fetch', 'origin', 'main'],
        check=True
    )

git_fetch()
```

---

## 📈 Monitoring

### Log Retries

```python
import logging

logging.basicConfig(level=logging.INFO)

@with_retry(max_retries=4, base_delay=2.0)
def monitored_call():
    # Automatic logging via rate_limit module
    return api_call()
```

### Custom Retry Callback

```python
def track_retries(attempt, exception):
    metrics.increment('retry_count')
    metrics.record('retry_reason', str(exception))

@with_retry(max_retries=4, on_retry=track_retries)
def tracked_call():
    return api_call()
```

---

## 🎓 Cheat Sheet

| Operation | Pattern | Example |
|-----------|---------|---------|
| Write file | `atomic_write(path, content)` | `atomic_write('/tmp/f.txt', 'data')` |
| Read file | `atomic_read(path)` | `content = atomic_read('/tmp/f.txt')` |
| Retry API | `@with_retry()` | `@with_retry()\ndef fetch(): ...` |
| Rate limit | `with RateLimiter()` | `with limiter: api_call()` |
| Plan mode | `enforce_plan()` | `plan = enforce_plan(...)` |
| Validate | `validate_agent(code)` | `report = validate_agent(code)` |

---

## ⚡ Performance Tips

1. **Batch file operations** when possible
2. **Adjust retry count** based on operation criticality
3. **Use rate limiter** for bulk API calls
4. **Cache glossary** instead of loading repeatedly
5. **Set appropriate lock timeouts** (longer for slow operations)

---

## 🚨 Common Gotchas

| Gotcha | Fix |
|--------|-----|
| Direct file write | Use `atomic_write()` |
| No retry on API call | Add `@with_retry()` |
| Skip Plan Mode | Call `enforce_plan()` |
| Ignore glossary | Load and reference it |
| Wrong retry exceptions | Specify `retryable_exceptions` |
| Too many retries | Adjust `max_retries` |

---

## 📞 Need Help?

- **Architecture:** `docs/ARCHITECTURE.md`
- **Full docs:** `README.md`
- **Plan Mode:** `prompts/plan_mode_template.md`
- **Glossary:** `prompts/glossary.json`
- **Source:** `tools/atomic_write.py`, `tools/rate_limit.py`

---

**Remember: Import, use, enforce. No exceptions! 🚀**
