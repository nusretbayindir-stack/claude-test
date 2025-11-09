# Context File Standard

## Overview

The Context File Standard defines a structured format for managing pipeline execution state, agent handoffs, and data flow across multi-agent systems. Each context file represents a snapshot of pipeline execution state at a specific point in time.

## Purpose

- **State Persistence**: Maintain execution state across agent transitions
- **Agent Handoff**: Enable seamless data transfer between pipeline agents
- **Audit Trail**: Track execution history and data lineage
- **Recovery**: Support resumption of interrupted pipelines
- **Monitoring**: Provide runtime insights and metrics

## File Location

Context files are stored in the project filesystem at:

```
state/context/{pipeline_id}/latest.context.json
```

Where `{pipeline_id}` is the unique identifier for the pipeline instance (e.g., `BRU-SYNDIC-001`).

## Schema Version 1.0

### Structure

```json
{
  "schema_version": "1.0",
  "pipeline": { ... },
  "agent": { ... },
  "inputs": { ... },
  "state": { ... },
  "outputs": { ... },
  "audit": { ... }
}
```

### Field Definitions

#### `schema_version` (string, required)

The version of the Context File Standard being used. Currently `"1.0"`.

**Example:**
```json
"schema_version": "1.0"
```

---

#### `pipeline` (object, required)

Identifies the pipeline instance and its metadata.

**Fields:**
- `id` (string, required): Unique pipeline identifier
- `city` (string, optional): Geographic location - city
- `country` (string, optional): Geographic location - country
- `industry` (string, optional): Industry vertical or domain
- `lang` (string, optional): Primary language code (ISO 639-1)

**Example:**
```json
"pipeline": {
  "id": "BRU-SYNDIC-001",
  "city": "Brussels",
  "country": "Belgium",
  "industry": "syndic",
  "lang": "FR"
}
```

---

#### `agent` (object, required)

Describes the current agent executing within the pipeline.

**Fields:**
- `name` (string, required): Agent identifier (e.g., "research", "outreach", "enrich")
- `step_order` (integer, required): Sequential position in pipeline (1-based)
- `started_at` (string, required): ISO 8601 timestamp when agent started
- `finished_at` (string, optional): ISO 8601 timestamp when agent completed
- `version` (string, required): Agent version identifier (format: YYYY.MM.DD-r{revision})

**Example:**
```json
"agent": {
  "name": "research",
  "step_order": 1,
  "started_at": "2025-11-09T14:32:00Z",
  "finished_at": "2025-11-09T15:47:23Z",
  "version": "2025.11.10-r1"
}
```

---

#### `inputs` (object, optional)

Configuration and parameters passed to the current agent. Structure is agent-specific.

**Example:**
```json
"inputs": {
  "planning": {
    "mode": "deep",
    "sources": ["linkedin", "gmaps", "chamber"],
    "output_format": "csv"
  }
}
```

---

#### `state` (object, required)

Current execution state and runtime metrics.

**Fields:**
- `status` (string, required): Execution status
  - Valid values: `"pending"`, `"running"`, `"completed"`, `"failed"`, `"paused"`
- `metrics` (object, optional): Agent-specific metrics and counters

**Example:**
```json
"state": {
  "status": "completed",
  "metrics": {
    "records_count": 132,
    "duration_seconds": 4523,
    "api_calls": 847
  }
}
```

---

#### `outputs` (object, optional)

Results produced by the agent and handoff instructions for the next agent.

**Fields:**
- `handoff` (object, optional): Instructions for the next agent in the pipeline
  - `next_agent` (string, required): Name of the next agent to execute
  - `required` (array of strings, optional): Validation requirements that must be satisfied
  - `payload` (object, required): Data package for the next agent

**Example:**
```json
"outputs": {
  "handoff": {
    "next_agent": "outreach",
    "required": ["records_count>=100"],
    "payload": {
      "list_ready": true,
      "prospect_table": "accounts_prospects"
    }
  }
}
```

---

#### `audit` (object, required)

Audit trail and data integrity information.

**Fields:**
- `checksum` (string, required): SHA-256 hash of critical data (format: `"sha256:{hash}"`)
- `last_writer` (string, required): Identifier of the agent/process that last updated this file
- `updated_at` (string, optional): ISO 8601 timestamp of last update

**Example:**
```json
"audit": {
  "checksum": "sha256:a3c7f8b9e1d2c4f5a6b7c8d9e0f1a2b3c4d5e6f7a8b9c0d1e2f3a4b5c6d7e8f9",
  "last_writer": "research@syndicflow",
  "updated_at": "2025-11-09T15:47:23Z"
}
```

---

## Complete Example

```json
{
  "schema_version": "1.0",
  "pipeline": {
    "id": "BRU-SYNDIC-001",
    "city": "Brussels",
    "country": "Belgium",
    "industry": "syndic",
    "lang": "FR"
  },
  "agent": {
    "name": "research",
    "step_order": 1,
    "started_at": "2025-11-09T14:32:00Z",
    "finished_at": "2025-11-09T15:47:23Z",
    "version": "2025.11.10-r1"
  },
  "inputs": {
    "planning": {
      "mode": "deep",
      "sources": ["linkedin", "gmaps", "chamber"],
      "output_format": "csv"
    }
  },
  "state": {
    "status": "completed",
    "metrics": {
      "records_count": 132
    }
  },
  "outputs": {
    "handoff": {
      "next_agent": "outreach",
      "required": ["records_count>=100"],
      "payload": {
        "list_ready": true,
        "prospect_table": "accounts_prospects"
      }
    }
  },
  "audit": {
    "checksum": "sha256:a3c7f8b9e1d2c4f5a6b7c8d9e0f1a2b3c4d5e6f7a8b9c0d1e2f3a4b5c6d7e8f9",
    "last_writer": "research@syndicflow"
  }
}
```

## Best Practices

### 1. Atomicity
- Write context files atomically (write to temp file, then rename)
- Prevent partial writes that could corrupt state

### 2. Versioning
- Always include `schema_version` for forward compatibility
- Support migration paths when schema evolves

### 3. Validation
- Validate `outputs.handoff.required` conditions before agent transitions
- Fail fast if requirements are not met

### 4. Timestamps
- Use UTC timezone for all timestamps
- Follow ISO 8601 format: `YYYY-MM-DDTHH:mm:ssZ`

### 5. Checksums
- Calculate checksum over critical output data, not the entire context file
- Verify checksums when loading context for data integrity

### 6. Error Handling
- Set `state.status` to `"failed"` and include error details in `state.error`
- Preserve context file even on failure for debugging

### 7. Idempotency
- Design agents to be idempotent when possible
- Use context file to detect and skip already-completed work

## Validation Rules

### Required Fields
- `schema_version`, `pipeline.id`, `agent.name`, `agent.step_order`, `agent.version`, `state.status`, `audit.checksum`, `audit.last_writer`

### Status Transitions
Valid state transitions:
- `pending` → `running`
- `running` → `completed` | `failed` | `paused`
- `paused` → `running`
- `failed` → `running` (retry)

### Handoff Requirements
- If `outputs.handoff` is present, `next_agent` must be specified
- `required` array entries should be evaluable expressions
- `payload` should contain all data needed by the next agent

## File Operations

### Reading Context
```python
import json
from pathlib import Path

def load_context(pipeline_id: str) -> dict:
    path = Path(f"state/context/{pipeline_id}/latest.context.json")
    with path.open('r') as f:
        return json.load(f)
```

### Writing Context
```python
import json
import hashlib
from pathlib import Path
from datetime import datetime

def save_context(pipeline_id: str, context: dict) -> None:
    # Ensure directory exists
    path = Path(f"state/context/{pipeline_id}")
    path.mkdir(parents=True, exist_ok=True)

    # Add audit trail
    context["audit"]["updated_at"] = datetime.utcnow().isoformat() + "Z"

    # Atomic write
    temp_file = path / "latest.context.json.tmp"
    final_file = path / "latest.context.json"

    with temp_file.open('w') as f:
        json.dump(context, f, indent=2)

    temp_file.rename(final_file)
```

## Future Enhancements (v2.0 Considerations)

- **Encryption**: Support for encrypted sensitive data in context
- **Compression**: Optional compression for large context files
- **History**: Maintain versioned history instead of only `latest.context.json`
- **Snapshots**: Periodic snapshots for long-running pipelines
- **Schema Registry**: Central registry for agent-specific input/output schemas
- **Distributed Locking**: Coordination for multi-writer scenarios

---

**Version**: 1.0
**Last Updated**: 2025-11-09
**Status**: Active
