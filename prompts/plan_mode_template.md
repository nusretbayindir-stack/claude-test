# Plan Mode Template

## CRITICAL REQUIREMENT

**NEVER start a pipeline or complex operation without Plan Mode approval.**

The Meta Agent enforces this requirement. All agents MUST follow this template.

---

## Plan Mode Format

```
═══════════════════════════════════════════════════════════
PLAN MODE - APPROVAL REQUIRED
═══════════════════════════════════════════════════════════

Operation Type: [pipeline|deployment|migration|bulk_update|etc.]
Description: [Clear description of what will be done]
Estimated Duration: [Time estimate]

Planned Steps (N):
  1. [First step with clear action]
  2. [Second step with clear action]
  3. [Third step with clear action]
  ...
  N. [Final step with clear action]

Dependencies:
  - [External API: service_name]
  - [File operations: /path/to/files]
  - [Database: database_name]

Risks:
  - [Potential risk 1 and mitigation]
  - [Potential risk 2 and mitigation]

Rollback Plan:
  1. [How to undo step 1]
  2. [How to undo step 2]
  ...

═══════════════════════════════════════════════════════════
Waiting for user approval...
═══════════════════════════════════════════════════════════
```

---

## When Plan Mode is Required

Plan Mode is **MANDATORY** for:

1. **Pipeline Executions**
   - Multi-stage data processing
   - Build/test/deploy sequences
   - ETL operations

2. **Multi-Step Operations** (>3 steps)
   - Any operation with more than 3 distinct steps
   - Operations affecting multiple systems

3. **Operations Affecting Multiple Files**
   - Bulk file updates
   - Directory restructuring
   - Mass migrations

4. **External API Integrations**
   - API calls to external services
   - Database operations
   - Network operations

5. **System Configuration Changes**
   - Config file updates
   - Environment changes
   - Permission modifications

---

## Plan Mode is NOT Required for

1. **Single, simple operations**
   - Reading a single file
   - Single atomic write
   - Simple query

2. **Read-only operations**
   - File reads
   - Status checks
   - Queries without side effects

3. **Trivial tasks**
   - Logging
   - Simple calculations
   - String formatting

---

## Integration with Meta Agent

```python
from agents.meta_agent import enforce_plan

# Before starting complex operation
plan = enforce_plan(
    operation_type="pipeline",
    description="Process user data and generate reports",
    steps=[
        "Load user data from database",
        "Transform data using business rules",
        "Generate PDF reports",
        "Upload reports to S3",
        "Send notification emails"
    ]
)

# Meta Agent will:
# 1. Present plan to user
# 2. Wait for approval
# 3. Return plan context with status

if plan.status == PlanStatus.APPROVED:
    # Proceed with operation
    execute_pipeline()
elif plan.status == PlanStatus.REJECTED:
    # Handle rejection
    print(f"Plan rejected: {plan.user_feedback}")
else:
    # Plan is pending
    print("Waiting for user approval...")
```

---

## Best Practices

### ✅ DO

- Present clear, concise steps
- Include estimated duration
- List all dependencies
- Identify risks and mitigations
- Provide rollback plan
- Wait for approval before execution

### ❌ DON'T

- Skip Plan Mode for complex operations
- Start execution before approval
- Hide risks or dependencies
- Present vague or unclear steps
- Omit rollback plan

---

## Example Plans

### Example 1: Data Pipeline

```
Operation Type: pipeline
Description: Process daily user activity logs and update analytics dashboard
Estimated Duration: 15-20 minutes

Planned Steps (5):
  1. Fetch activity logs from S3 (last 24 hours)
  2. Parse and validate log entries
  3. Aggregate metrics (page views, user sessions, errors)
  4. Update PostgreSQL analytics tables
  5. Trigger dashboard refresh

Dependencies:
  - External API: AWS S3 (read access)
  - Database: analytics_db (write access)
  - Network: stable connection required

Risks:
  - S3 rate limiting → Mitigation: retry with exponential backoff (2s, 4s, 8s, 16s)
  - Database deadlock → Mitigation: use transaction with timeout
  - Partial data → Mitigation: atomic writes with rollback on failure

Rollback Plan:
  1. Revert database changes using transaction rollback
  2. Keep previous day's analytics intact
  3. Log failure for manual investigation
```

### Example 2: Deployment

```
Operation Type: deployment
Description: Deploy new authentication service to production
Estimated Duration: 30-45 minutes

Planned Steps (7):
  1. Run test suite on staging
  2. Build Docker image
  3. Push image to registry
  4. Update Kubernetes deployment config
  5. Apply rolling update (zero downtime)
  6. Verify health checks
  7. Monitor error rates for 10 minutes

Dependencies:
  - External API: Docker Registry (push access)
  - Kubernetes cluster (production)
  - Monitoring: Datadog, PagerDuty

Risks:
  - Failed health checks → Mitigation: automatic rollback
  - Increased error rates → Mitigation: immediate rollback + alert
  - Registry push failure → Mitigation: retry with backoff

Rollback Plan:
  1. kubectl rollout undo deployment/auth-service
  2. Verify previous version health checks
  3. Investigate failure in staging environment
```

### Example 3: Migration

```
Operation Type: migration
Description: Migrate user preferences from MongoDB to PostgreSQL
Estimated Duration: 2-3 hours

Planned Steps (8):
  1. Create PostgreSQL schema for user preferences
  2. Export data from MongoDB (read-only)
  3. Transform data to PostgreSQL format
  4. Validate data integrity (checksums)
  5. Import to PostgreSQL in batches (1000 records/batch)
  6. Verify record counts match
  7. Run data quality checks
  8. Switch application to use PostgreSQL

Dependencies:
  - Database: MongoDB (read access)
  - Database: PostgreSQL (write access)
  - Downtime window: 1-hour maintenance window available

Risks:
  - Data loss → Mitigation: keep MongoDB as backup for 30 days
  - Schema mismatch → Mitigation: extensive validation before switch
  - Performance degradation → Mitigation: test queries on staging

Rollback Plan:
  1. Switch application back to MongoDB
  2. Keep PostgreSQL data for investigation
  3. Fix issues and retry migration next week
```

---

## Agent Prompt Template

Include this in every agent prompt:

```
CRITICAL REQUIREMENTS:

1. ATOMIC WRITE PATTERN:
   - Write to temporary file (use tempfile module)
   - Use os.rename() to atomically replace target file
   - Acquire lock file before operation
   - Release lock after completion

   Example:
   from tools.atomic_write import atomic_write
   atomic_write('/path/file.txt', content)

2. RETRY/BACKOFF POLICY:
   - Max retries: 4
   - Delays: 2s, 4s, 8s, 16s (exponential backoff)
   - Handle transient failures gracefully
   - Log each retry attempt

   Example:
   from tools.rate_limit import with_retry

   @with_retry(max_retries=4, base_delay=2.0)
   def api_call():
       # Your code here
       pass

3. PLAN MODE REQUIREMENT:
   - NEVER start pipeline without Plan Mode
   - Always invoke Plan Mode first
   - Wait for user approval of plan
   - Only then proceed with execution

   Example:
   from agents.meta_agent import enforce_plan

   plan = enforce_plan(
       operation_type="pipeline",
       description="Your operation",
       steps=["Step 1", "Step 2", ...]
   )

   if plan.status == PlanStatus.APPROVED:
       execute_operation()

4. GLOSSARY CONSISTENCY:
   - Reference prompts/glossary.json for all terminology
   - Use consistent terms across languages (en/tr)
   - Follow established patterns
```

---

## Meta Agent Enforcement

The Meta Agent automatically:

1. ✅ Detects complex operations
2. ✅ Forces Plan Mode activation
3. ✅ Presents plan to user
4. ✅ Waits for approval
5. ✅ Blocks execution without approval
6. ✅ Validates agent compliance
7. ✅ Ensures best practices

**No exceptions. No bypass. No shortcuts.**

---

## Questions?

Refer to:
- `prompts/glossary.json` - Terminology reference
- `agents/meta_agent.py` - Implementation details
- `tools/atomic_write.py` - Atomic write patterns
- `tools/rate_limit.py` - Retry/backoff patterns
