# Claude Code Web - Best Practices Setup

**Atomic Write + Rate Limiting + Plan Mode Enforcement**

---

## 🎯 Overview

This repository implements critical best practices for Claude Code Web environments:

1. **Atomic Write Pattern** - Prevents file write/read race conditions
2. **Rate Limit with Retry/Backoff** - Handles transient failures gracefully
3. **Multilingual Glossary** - Ensures consistent terminology across agents
4. **Plan Mode Enforcement** - Requires approval before complex operations

---

## 🚀 Quick Start

### 1. Import Utilities

```python
# Required imports for all agents
from tools.atomic_write import atomic_write, atomic_read
from tools.rate_limit import with_retry, RateLimitConfig
```

### 2. Atomic File Operations

```python
# ✅ CORRECT - Atomic write with lock
atomic_write('/path/to/file.txt', 'content', encoding='utf-8')

# ❌ WRONG - Race condition!
with open('/path/to/file.txt', 'w') as f:
    f.write('content')
```

### 3. Retry with Backoff

```python
# ✅ CORRECT - Retry with exponential backoff
@with_retry(max_retries=4, base_delay=2.0)
def api_call():
    response = requests.get('https://api.example.com/data')
    return response.json()

# ❌ WRONG - No retry on failure
def api_call():
    return requests.get('https://api.example.com/data').json()
```

### 4. Plan Mode (for complex operations)

```python
from agents.meta_agent import enforce_plan, PlanStatus

# Enforce plan before execution
plan = enforce_plan(
    operation_type="pipeline",
    description="Process user data and generate reports",
    steps=[
        "Load data from database",
        "Transform data",
        "Generate reports",
        "Upload to S3"
    ]
)

if plan.status == PlanStatus.APPROVED:
    execute_pipeline()
```

---

## 📁 Project Structure

```
claude-test/
├── agents/              # Agent implementations
│   └── meta_agent.py   # Meta agent with Plan Mode enforcement
├── docs/               # Documentation
│   └── .keep
├── graphs/             # Workflow graphs
│   └── .keep
├── prompts/            # Agent prompts and templates
│   ├── glossary.json           # Multilingual terminology reference
│   └── plan_mode_template.md  # Plan Mode documentation
├── scripts/            # Utility scripts
│   └── .keep
├── state/              # State management
│   └── context/
│       └── .keep
├── tools/              # Core utilities
│   ├── atomic_write.py  # Atomic write with lock files
│   └── rate_limit.py    # Retry/backoff implementation
└── README.md           # This file
```

---

## 🔑 Key Concepts

### 1. Atomic Write Pattern

**Problem:** File write/read race conditions can corrupt data.

**Solution:** Write to temp file → rename to target (atomic operation)

```python
from tools.atomic_write import AtomicWriter

writer = AtomicWriter()

# Pattern:
# 1. Write to temporary file
# 2. Use os.rename() for atomic replacement
# 3. Lock file prevents concurrent access

writer.write('/path/to/file.txt', 'content')
```

**Benefits:**
- ✅ No partial writes
- ✅ No race conditions
- ✅ Automatic lock management
- ✅ Safe concurrent access

### 2. Rate Limit & Retry

**Problem:** External calls can fail due to transient errors or rate limits.

**Solution:** Exponential backoff with configurable retries.

```python
from tools.rate_limit import with_retry, RateLimitConfig

# Default: 4 retries with delays [2s, 4s, 8s, 16s]
@with_retry()
def fetch_data():
    return requests.get('https://api.example.com').json()

# Custom configuration
config = RateLimitConfig(
    max_retries=5,
    base_delay=1.0,
    max_delay=30.0
)

result = config.execute(lambda: api_call())
```

**Benefits:**
- ✅ Handles transient failures
- ✅ Respects rate limits
- ✅ Configurable backoff strategy
- ✅ Automatic logging

### 3. Multilingual Glossary

**Problem:** Inconsistent terminology across agents and languages.

**Solution:** Central glossary (`prompts/glossary.json`) with all terms.

```json
{
  "core_concepts": {
    "atomic_write": {
      "en": "atomic write",
      "tr": "atomik yazma",
      "pattern": "temp_file.write() → os.rename(temp_file, target)"
    }
  }
}
```

**Benefits:**
- ✅ Consistent terminology
- ✅ Multilingual support (EN/TR)
- ✅ Clear patterns and examples
- ✅ Single source of truth

### 4. Plan Mode Enforcement

**Problem:** Complex operations started without user approval.

**Solution:** Meta Agent enforces Plan Mode before execution.

```python
from agents.meta_agent import enforce_plan

# REQUIRED for:
# - Pipelines
# - Multi-step operations (>3 steps)
# - External API integrations
# - System configuration changes

plan = enforce_plan(
    operation_type="deployment",
    description="Deploy new feature to production",
    steps=["Build", "Test", "Deploy", "Verify"]
)

# Meta Agent will:
# 1. Present plan to user
# 2. Wait for approval
# 3. Block execution until approved
```

**Benefits:**
- ✅ User visibility into operations
- ✅ Prevents accidental destructive actions
- ✅ Clear rollback plans
- ✅ Risk identification

---

## 📖 Documentation

| File | Description |
|------|-------------|
| `README.md` | This file - overview and quick start |
| `prompts/glossary.json` | Multilingual terminology reference |
| `prompts/plan_mode_template.md` | Plan Mode documentation and examples |
| `tools/atomic_write.py` | Atomic write implementation |
| `tools/rate_limit.py` | Rate limit and retry implementation |
| `agents/meta_agent.py` | Meta agent with enforcement |

---

## 🛠️ Usage Examples

### Example 1: Safe File Write

```python
from tools.atomic_write import atomic_write
import json

# Safely write JSON data
data = {"user": "john", "score": 100}
atomic_write(
    '/data/scores.json',
    json.dumps(data, indent=2),
    encoding='utf-8'
)

# Pattern used:
# 1. Create temp file: /data/.scores.json.XXXXXX.tmp
# 2. Write data to temp file
# 3. Acquire lock: /data/scores.json.lock
# 4. os.rename(temp, target) - atomic!
# 5. Release lock
```

### Example 2: Retry API Call

```python
from tools.rate_limit import with_retry
import requests

@with_retry(max_retries=4, base_delay=2.0)
def fetch_user_data(user_id: str):
    """
    Fetch user data with automatic retry.

    Retries on:
    - ConnectionError
    - TimeoutError
    - OSError

    Delays: 2s, 4s, 8s, 16s (exponential backoff)
    """
    response = requests.get(f'https://api.example.com/users/{user_id}')
    response.raise_for_status()
    return response.json()

# Usage
try:
    user = fetch_user_data('12345')
except Exception as e:
    print(f"Failed after retries: {e}")
```

### Example 3: Rate Limiter

```python
from tools.rate_limit import RateLimiter

# Limit to 10 calls per second
limiter = RateLimiter(rate=10, per=1.0)

for i in range(100):
    with limiter:
        api_call()  # Automatically throttled to 10/sec
```

### Example 4: Complex Pipeline with Plan Mode

```python
from agents.meta_agent import enforce_plan, PlanStatus
from tools.atomic_write import atomic_write
from tools.rate_limit import with_retry

def run_etl_pipeline():
    """ETL pipeline with Plan Mode enforcement."""

    # 1. Enforce Plan Mode
    plan = enforce_plan(
        operation_type="pipeline",
        description="Daily ETL pipeline for user analytics",
        steps=[
            "Extract user events from database",
            "Transform events into analytics format",
            "Load analytics to data warehouse",
            "Generate summary reports",
            "Send notification emails"
        ]
    )

    if plan.status != PlanStatus.APPROVED:
        print("Pipeline not approved. Exiting.")
        return

    # 2. Execute with best practices

    # Step 1: Extract (with retry)
    @with_retry(max_retries=4, base_delay=2.0)
    def extract_events():
        # Database query with retry
        return db.query("SELECT * FROM events WHERE date = TODAY()")

    events = extract_events()

    # Step 2: Transform
    analytics = transform_events(events)

    # Step 3: Load (atomic write)
    atomic_write(
        '/data/analytics/daily_report.json',
        json.dumps(analytics, indent=2)
    )

    # Step 4: Generate reports (atomic write)
    report = generate_report(analytics)
    atomic_write(
        '/reports/daily_summary.pdf',
        report,
        encoding=None  # Binary mode
    )

    # Step 5: Send emails (with retry)
    @with_retry(max_retries=4, base_delay=2.0)
    def send_notifications():
        return email_service.send(report)

    send_notifications()

    print("Pipeline completed successfully!")

# Run pipeline
run_etl_pipeline()
```

### Example 5: Create New Agent

```python
from agents.meta_agent import MetaAgent

# Generate agent template with best practices
meta = MetaAgent()
template = meta.generate_agent_template("data_processor", language="en")

# Save template
with open('agents/data_processor.py', 'w') as f:
    f.write(template)

# Template includes:
# - Atomic write imports
# - Retry/backoff decorators
# - Glossary loading
# - Best practice examples
```

---

## ✅ Best Practices Checklist

Every agent MUST:

- [ ] Import `atomic_write` and `atomic_read` from `tools.atomic_write`
- [ ] Import `with_retry` and `RateLimitConfig` from `tools.rate_limit`
- [ ] Use `atomic_write()` for ALL file write operations
- [ ] Use `@with_retry()` decorator for ALL external calls
- [ ] Reference `prompts/glossary.json` for consistent terminology
- [ ] Enforce Plan Mode for complex operations (>3 steps)
- [ ] Never use direct file writes (`open(path, 'w')`)
- [ ] Never make external calls without retry logic
- [ ] Never start pipelines without Plan Mode approval

---

## ❌ Common Mistakes

### Mistake 1: Direct File Write

```python
# ❌ WRONG - Race condition!
with open('/data/file.txt', 'w') as f:
    f.write('data')

# ✅ CORRECT
from tools.atomic_write import atomic_write
atomic_write('/data/file.txt', 'data')
```

### Mistake 2: No Retry Logic

```python
# ❌ WRONG - Fails on transient errors
def fetch():
    return requests.get('https://api.example.com').json()

# ✅ CORRECT
from tools.rate_limit import with_retry

@with_retry(max_retries=4, base_delay=2.0)
def fetch():
    return requests.get('https://api.example.com').json()
```

### Mistake 3: Skipping Plan Mode

```python
# ❌ WRONG - No user approval
def deploy_to_production():
    build()
    test()
    deploy()

# ✅ CORRECT
from agents.meta_agent import enforce_plan, PlanStatus

def deploy_to_production():
    plan = enforce_plan(
        operation_type="deployment",
        description="Deploy to production",
        steps=["Build", "Test", "Deploy"]
    )

    if plan.status == PlanStatus.APPROVED:
        build()
        test()
        deploy()
```

---

## 🔍 Validation

Validate agent compliance:

```python
from agents.meta_agent import validate_agent

# Read agent code
with open('agents/my_agent.py', 'r') as f:
    agent_code = f.read()

# Validate
report = validate_agent(agent_code)

if report["compliant"]:
    print("✅ Agent follows best practices")
else:
    print("❌ Errors:", report["errors"])
    print("⚠️  Warnings:", report["warnings"])
    print("💡 Suggestions:", report["suggestions"])
```

---

## 🌍 Multilingual Support

The glossary supports multiple languages (currently EN/TR):

```python
from agents.meta_agent import MetaAgent

meta = MetaAgent()

# Get instruction in English
instruction_en = meta.get_instruction("atomic_write_template", language="en")

# Get instruction in Turkish
instruction_tr = meta.get_instruction("atomic_write_template", language="tr")
```

---

## 📊 Retry Configuration

Default retry configuration:

```python
{
  "max_retries": 4,
  "delays": [2, 4, 8, 16],  # seconds (exponential backoff)
  "retryable_exceptions": [
    "ConnectionError",
    "TimeoutError",
    "OSError"
  ]
}
```

For git operations (as specified in requirements):

```python
# Git push/fetch/pull with retry
@with_retry(max_retries=4, base_delay=2.0)
def git_push():
    subprocess.run(['git', 'push', '-u', 'origin', 'branch'], check=True)

# Delays: 2s, 4s, 8s, 16s
# Only retry on network failures, NOT authentication failures
```

---

## 🎓 Learning Resources

1. **Start here:** `README.md` (this file)
2. **Terminology:** `prompts/glossary.json`
3. **Plan Mode:** `prompts/plan_mode_template.md`
4. **Implementation:** `tools/atomic_write.py` and `tools/rate_limit.py`
5. **Examples:** `agents/meta_agent.py`

---

## 🤝 Contributing

When adding new agents:

1. Use `meta_agent.generate_agent_template()` to create boilerplate
2. Follow the checklist in "Best Practices"
3. Validate with `meta_agent.validate_agent_compliance()`
4. Reference glossary for terminology
5. Add Plan Mode for complex operations

---

## 📝 License

This setup implements best practices for Claude Code Web environments.

---

## 🎯 Summary

**Three Core Principles:**

1. **Atomic Writes** - No race conditions, ever.
2. **Retry/Backoff** - Handle failures gracefully.
3. **Plan Mode** - User approval for complex operations.

**One Simple Rule:**

**Import, use, enforce. No exceptions.**

```python
from tools.atomic_write import atomic_write, atomic_read
from tools.rate_limit import with_retry
from agents.meta_agent import enforce_plan

# Now you're ready! 🚀
```

---

**Happy coding! 🎉**
