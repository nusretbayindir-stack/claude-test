# System Architecture

## Overview

This agent system implements a comprehensive quality assurance framework with multiple layers of guardrails and validation.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                         User Request                         │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                      Agent System                            │
│  ┌────────────────────────────────────────────────────────┐ │
│  │            System Prompt Template                       │ │
│  │  (Includes all 9 frameworks built-in)                  │ │
│  └────────────────────────────────────────────────────────┘ │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│              Phase 1: Pre-Execution Guardrails              │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │   PSL    │  │ Outcome  │  │ Scarcity │  │   Risk   │   │
│  │ Analysis │→ │  First   │→ │  Check   │→ │ Reversal │   │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘   │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│              Phase 2: Task Execution                         │
│  ┌────────────────────────────────────────────────────────┐ │
│  │  Execute task using optimal approach                    │ │
│  │  (informed by guardrails)                               │ │
│  └────────────────────────────────────────────────────────┘ │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│           Phase 3: Output Validation (if critical)           │
│  ┌────────────────────────────────────────────────────────┐ │
│  │              Validation Agent                           │ │
│  │  ┌──────────────────────────────────────────────────┐  │ │
│  │  │  • Format validation                              │  │ │
│  │  │  • Completeness check                             │  │ │
│  │  │  • Accuracy verification                          │  │ │
│  │  │  • Consistency check                              │  │ │
│  │  │  • Safety/Security review                         │  │ │
│  │  │  • Usability assessment                           │  │ │
│  │  └──────────────────────────────────────────────────┘  │ │
│  └────────────────────────────────────────────────────────┘ │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│           Phase 4: Quality Checks                            │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐                  │
│  │ Rocket 9 │→ │  Ask×3   │→ │   BAMF   │                  │
│  │ Checklist│  │ Protocol │  │  Check   │                  │
│  └──────────┘  └──────────┘  └──────────┘                  │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
                    ┌─────────┐
                    │  Pass?  │
                    └────┬────┘
                         │
              ┌──────────┴──────────┐
              │                     │
             YES                   NO
              │                     │
              ▼                     ▼
       ┌──────────────┐      ┌──────────────┐
       │   Deliver    │      │  Fix Issues  │
       │   to User    │      │  & Re-check  │
       └──────────────┘      └──────┬───────┘
                                    │
                                    │
                                    └──────┐
                                           │
                                           ▼
                                    [Loop back to validation]
```

## Component Details

### 1. System Prompt Template

**Location**: `prompts/system_prompt_template.md`

**Purpose**: Provides base instructions for all agents with embedded frameworks

**Contents**:
- PSL framework
- Outcome-first thinking
- Scarcity mindset
- Risk reversal
- 5-Day Sprint principles
- Rocket 9 checklist
- Ask×3 protocol
- BAMF principles
- Honesty protocol
- Validation trigger instructions

### 2. Guardrail Enforcement Engine

**Location**: `agents/guardrails/enforcement.py`

**Purpose**: Implements all quality frameworks programmatically

**Key Classes**:
- `GuardrailEnforcement`: Main enforcement class
- `PSLResult`: PSL analysis result
- `OutcomeDefinition`: Outcome-first definition
- `RiskAssessment`: Risk analysis result

**Methods**:
- `apply_psl()`: Analyze problem-solution-learn
- `apply_outcome_first()`: Define outcomes
- `apply_scarcity()`: Check efficiency
- `apply_risk_reversal()`: Assess risks
- `apply_rocket9()`: Quality checklist
- `apply_ask3()`: Triple-check protocol
- `apply_bamf()`: Facilitation principles
- `apply_honesty_protocol()`: Certainty levels

### 3. Validation Agent

**Location**: `agents/validators/validation_agent.py`

**Purpose**: Validate critical outputs before delivery

**Key Classes**:
- `ValidationAgent`: Main validator
- `ValidationResult`: Validation outcome
- `OutputType`: Enum of output types

**Validation Process**:
1. Apply Rocket 9 framework
2. Run output-type-specific checks
3. Generate quality score (0-100)
4. Return detailed report with issues

**Supported Output Types**:
- CSV lists
- Excel exports
- PDF quotes
- Markdown proposals
- Proof packages
- Financial calculations
- Legal documents
- Production code
- Data migrations

### 4. Quality Checker Utility

**Location**: `scripts/quality_check.py`

**Purpose**: CLI tool for manual quality checks

**Features**:
- Run validation checks
- Apply guardrails
- Generate quality reports (JSON, Markdown, Text)
- Exit codes (0=pass, 1=fail)

**Usage**:
```bash
python scripts/quality_check.py \
  --output data.csv \
  --type csv_list \
  --task "Generate report" \
  --format markdown
```

### 5. Agent Configuration

**Location**: `agents/agent_config.yaml`

**Purpose**: Configure agents, validation triggers, and quality rules

**Structure**:
```yaml
base_agent_config:
  guardrails_enabled: true
  validation_required: true

agents:
  [agent_name]:
    purpose: "..."
    validation_triggers: [...]
    quality_checks: [...]

global_settings:
  enforce_honesty_protocol: true
  require_validation_for_critical: true

validation_rules:
  [output_type]:
    - [validation rule 1]
    - [validation rule 2]
```

### 6. Guardrail Rules

**Location**: `agents/guardrails/rules.yaml`

**Purpose**: Define enforcement rules and thresholds

**Sections**:
- PSL rules
- Outcome-first rules
- Scarcity rules
- Risk reversal rules
- Honesty protocol rules
- Rocket 9 rules (with weights)
- Ask×3 rules
- BAMF rules
- 5-Day Sprint rules
- Validation trigger rules

## Data Flow

### Normal Task Flow

1. User provides task description
2. Agent applies PSL framework
3. Agent defines outcome using Outcome-First
4. Agent checks for efficiency (Scarcity)
5. Agent assesses risks (Risk Reversal)
6. Agent executes task
7. Agent applies Rocket 9 quality checks
8. Agent triple-checks with Ask×3
9. Agent delivers output

### Critical Output Flow

1-6. [Same as normal flow]
7. **Agent triggers Validation Agent**
8. Validation Agent runs comprehensive checks
9. If validation fails:
   - Agent reviews issues
   - Agent fixes problems
   - Agent re-validates
   - Loop until pass
10. If validation passes:
    - Agent applies Rocket 9
    - Agent applies Ask×3
    - Agent delivers output

## Quality Scoring

### Validation Score (60% of total)

Base score: 100 points

Deductions:
- Critical error: -15 points each
- Warning: -5 points each
- Minimum: 0 points

### Rocket 9 Score (40% of total)

Each check: 11.1 points (9 checks = 100 points)

### Overall Score

```
Overall = (Validation × 0.6) + (Rocket9 × 0.4)
```

**Thresholds**:
- ≥ 85: Excellent
- ≥ 70: Acceptable
- < 70: Needs improvement

## Error Handling

### Validation Failures

When validation fails:
1. Block delivery to user
2. Log issues and warnings
3. Provide detailed feedback
4. Suggest fixes
5. Require re-validation

### Guardrail Violations

When guardrails are violated:
1. Log violation
2. Apply enforcement action (based on rules)
3. For critical violations: halt execution
4. For warnings: continue with logged warning

### Honesty Protocol

When confidence < 70%:
1. Mark certainty level clearly
2. Admit uncertainty
3. Suggest ways to verify
4. Don't fabricate

## Extension Points

### Adding New Output Types

1. Add to `OutputType` enum in `validation_agent.py`
2. Create `_validate_[type]()` method
3. Update `validate()` to call new method
4. Add rules to `validation_rules` in config

### Adding New Frameworks

1. Add method to `GuardrailEnforcement` class
2. Add rules to `guardrails/rules.yaml`
3. Update system prompt template
4. Document in `GUARDRAILS.md`

### Creating Custom Agents

1. Extend base agent or create new class
2. Load system prompt template
3. Apply guardrails in `process()` method
4. Trigger validation for critical outputs
5. See `example_agent.py` for reference

## Performance Considerations

### Token Usage

- System prompt template: ~2000 tokens
- PSL analysis: ~200 tokens
- Validation check: ~500 tokens
- Total overhead: ~3000 tokens per task

**Optimization**: Scarcity mindset ensures efficient usage

### Execution Time

- Pre-execution guardrails: <100ms
- Task execution: [varies by task]
- Validation: ~200ms
- Quality checks: ~100ms
- Total overhead: ~400ms

### Caching

- System prompts: Cached per agent
- Validation rules: Loaded once at startup
- Guardrail rules: Loaded once at startup

## Security Considerations

### Code Validation

Production code automatically checked for:
- Dangerous patterns (eval, exec, system)
- Security vulnerabilities
- Missing error handling
- Insufficient documentation

### Data Validation

Sensitive data (financial, legal) requires:
- Extra validation steps
- Audit trail
- Source attribution
- Double-checking

### Risk Mitigation

High-risk operations require:
- Risk assessment before execution
- Mitigation strategies
- Fallback plans
- User confirmation (for destructive operations)

## Monitoring & Logging

### Quality Metrics

Logged for each task:
- Overall quality score
- Validation results
- Guardrails applied
- Issues encountered
- Time taken

### Audit Trail

For critical outputs:
- Original task
- Guardrail results
- Validation report
- Issues and fixes
- Final quality score
- Timestamp and agent ID

## Testing Strategy

### Unit Tests

Test each component:
- Validation agent checks
- Guardrail enforcement
- Quality scoring
- Output type handlers

### Integration Tests

Test full workflows:
- Normal task flow
- Critical output flow
- Validation failure recovery
- Honesty protocol activation

### Quality Tests

Verify quality standards:
- Minimum score thresholds
- Validation accuracy
- False positive rate
- False negative rate

---

**Last Updated**: 2025-11-10
**Version**: 1.0.0
