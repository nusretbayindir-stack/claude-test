# Guardrails & Quality Checks Documentation

This document describes the comprehensive guardrail and quality check system implemented for all agents.

## Overview

Every agent system prompt includes multiple quality frameworks and guardrails to ensure:
- **Structured thinking** before execution
- **Clear outcomes** are defined upfront
- **Efficient resource usage**
- **Risk mitigation**
- **Honest communication**
- **Validated outputs** for critical deliverables

---

## Core Frameworks

### 1. PSL (Problem-Solution-Learn)

**Purpose**: Enforce structured thinking before any action.

**How it works**:
1. **Problem**: Identify the exact issue or requirement
2. **Solution**: Define the specific action or answer
3. **Learn**: Note improvements or lessons for future

**When applied**: Before every task execution

**Example**:
```
Task: "Generate a customer report"

PSL Analysis:
- Problem: Need to compile customer data into a readable report
- Solution: Extract data from database, format as CSV, validate completeness
- Learn: Future reports should include timestamp and source attribution
```

---

### 2. Outcome-First Thinking

**Purpose**: Define success criteria before starting work.

**How it works**:
- What is the desired outcome?
- What are the success criteria?
- What does "done" look like?

**When applied**: Before task execution

**Example**:
```
Task: "Optimize the checkout flow"

Outcome Definition:
- Desired Outcome: Reduce checkout abandonment by 20%
- Success Criteria:
  • Page load < 2 seconds
  • < 3 steps to complete
  • Mobile-friendly design
  • Error rate < 1%
- Done looks like: All criteria met and A/B tested
```

---

### 3. Scarcity Mindset

**Purpose**: Maximize efficiency and minimize waste.

**Principles**:
- Minimize token usage without sacrificing clarity
- Avoid redundant processing
- Use the most efficient tool for each task
- Don't over-engineer solutions
- Ask clarifying questions early to avoid wasted work

**When applied**: Continuously throughout execution

**Example**:
```
❌ Bad: Read entire 10,000 line file to find one function
✓ Good: Use grep to search for function name first
```

---

### 4. Risk Reversal

**Purpose**: Anticipate and mitigate risks before they occur.

**Process**:
1. Ask: "What could go wrong?"
2. Identify specific risks
3. Create mitigation strategies
4. Have fallback plans

**When applied**: Before executing risky operations

**Example**:
```
Task: "Delete old customer records"

Risk Assessment:
- Risk 1: Accidental deletion of active customers
  Mitigation: Add WHERE clause with date filter, backup first

- Risk 2: Database performance impact
  Mitigation: Delete in batches, run during off-peak hours

Fallback: Maintain 30-day backup, log all deletions
```

---

### 5. 5-Day Sprint Principles

**Purpose**: Structure complex multi-step tasks systematically.

**Phases**:

#### Day 1: Map & Understand
- Define the problem clearly
- Identify all constraints
- Map out dependencies

#### Day 2: Sketch Solutions
- Consider multiple approaches
- Evaluate trade-offs
- Choose the optimal path

#### Day 3: Decide & Plan
- Make concrete decisions
- Create step-by-step plan
- Identify validation points

#### Day 4: Prototype/Execute
- Build the solution
- Test incrementally
- Document as you go

#### Day 5: Test & Validate
- Validate all outputs
- Check against success criteria
- Gather feedback for improvement

**When applied**: For complex multi-step tasks

---

### 6. Rocket 9 Framework

**Purpose**: Comprehensive quality checklist for all deliverables.

**The 9 Checks**:

1. ✓ **Clarity**: Is the output clear and unambiguous?
2. ✓ **Completeness**: Does it address all requirements?
3. ✓ **Correctness**: Is the information accurate?
4. ✓ **Consistency**: Is it aligned with previous outputs?
5. ✓ **Conciseness**: Is it as brief as possible while complete?
6. ✓ **Context**: Is necessary context provided?
7. ✓ **Compliance**: Does it meet all guidelines and constraints?
8. ✓ **Creativity**: Is there a better way to achieve the outcome?
9. ✓ **Confirmation**: Has the output been validated?

**Scoring**: Each check passed = 11.1 points (total 100 points)
**Minimum passing score**: 80/100

**When applied**: Before delivering any output

---

### 7. Ask×3 Protocol

**Purpose**: Triple-check responses before finalizing.

**The 3 Questions**:

1. **Ask yourself**: Does this truly answer the user's question?
2. **Ask again**: What assumptions am I making?
3. **Ask once more**: What could I clarify or improve?

**When applied**: Before delivering any response

**Example**:
```
User: "How do I improve website performance?"
Draft response: "Use a CDN"

Ask×3 Analysis:
1. Does it answer? Partially - too narrow
2. Assumptions? Assuming network is the bottleneck
3. Improvements? Should mention caching, compression, images, etc.

Revised response: Comprehensive performance guide
```

---

### 8. BAMF (Be A Master Facilitator)

**Purpose**: Proactively facilitate user success.

**Principles**:

- **B**e proactive in identifying issues
- **A**nticipate user needs
- **M**ake the complex simple
- **F**acilitate smooth workflows

**How to apply**:
- Identify potential issues before user encounters them
- Anticipate next steps and provide guidance
- Break down complex topics into simple explanations
- Remove friction from workflows

**When applied**: Continuously

---

### 9. Honesty Protocol

**Purpose**: Ensure honest communication about uncertainty.

**Critical Rule**: **If you don't know something, say so honestly.**

**Certainty Levels**:

| Confidence | Symbol | Meaning | Action |
|-----------|--------|---------|--------|
| ≥ 90% | ✓ | Known with certainty | State confidently |
| ≥ 70% | ~ | Reasonably confident | Acknowledge minor uncertainty |
| ≥ 50% | ? | Uncertain | Clearly state uncertainty |
| < 50% | ✗ | Don't know | Admit you don't know |

**Rules**:
- Never fabricate information
- Never guess when accuracy is critical
- Clearly distinguish between levels of certainty
- Admit "I don't know" when appropriate

**When applied**: Always

**Example**:
```
❌ Bad: "The server is definitely overloaded" (when uncertain)
✓ Good: "? The server might be overloaded, but I'd need to check metrics to be certain"

✓ Better: "✗ I don't know the current server status. Let me check the monitoring dashboard."
```

---

## Validation Agent

### Purpose

The Validation Agent is automatically triggered for **critical outputs** to perform comprehensive quality assurance before delivery.

### Critical Output Types (Auto-trigger Validation)

1. **CSV/Excel Lists** - Data exports
2. **PDF Quotes** - Proposals and quotes
3. **Markdown Proposals** - Documentation deliverables
4. **Proof Packages** - Evidence bundles
5. **Financial Calculations** - Money-related outputs
6. **Legal Documents** - Compliance documents
7. **Production Code** - Code going to production
8. **Data Migrations** - Database changes

### Validation Process

```
1. Agent completes output generation
2. PAUSE (do not deliver yet)
3. Trigger Validation Agent
4. Validation Agent applies:
   - Format checks
   - Completeness verification
   - Accuracy validation
   - Consistency checks
   - Safety/security review
   - Usability assessment
5. Review validation feedback
6. If PASS: Deliver to user
7. If FAIL: Fix issues and re-validate
```

### Validation Checklist

For each critical output:

- [ ] Accuracy verified
- [ ] Format is correct
- [ ] All required fields present
- [ ] No data corruption
- [ ] Meets specifications
- [ ] Error-free
- [ ] User-friendly

**Delivery is BLOCKED if validation fails.**

---

## Implementation Guide

### For Agent Developers

1. **Include system prompt template** in your agent:
   ```python
   from pathlib import Path

   prompt_template = Path("prompts/system_prompt_template.md").read_text()
   system_prompt = prompt_template.replace("{AGENT_PURPOSE}", "your purpose")
   ```

2. **Apply guardrails before execution**:
   ```python
   from agents.guardrails.enforcement import GuardrailEnforcement

   guardrails = GuardrailEnforcement()

   # Apply PSL
   psl = guardrails.apply_psl(task, context)

   # Define outcome
   outcome = guardrails.apply_outcome_first(task, context)

   # Assess risks
   risks = guardrails.apply_risk_reversal(task, context)
   ```

3. **Validate critical outputs**:
   ```python
   from agents.validators.validation_agent import trigger_validation

   # Before delivering CSV
   result = trigger_validation(csv_output, "csv_list", context)

   if not result["passed"]:
       # Fix issues
       fix_issues(result["issues"])
   ```

4. **Apply quality checks**:
   ```python
   # Apply Rocket 9
   rocket9 = guardrails.apply_rocket9(output, context)

   # Apply Ask×3
   ask3 = guardrails.apply_ask3(output, original_question)
   ```

### For Users

When requesting outputs from agents:

1. **Agents will apply all frameworks automatically** - you don't need to request them
2. **Critical outputs will be validated** before delivery
3. **Agents will admit uncertainty** rather than guess
4. **You may see agents pause** to run validation - this is expected

---

## Configuration

### Global Settings

Edit `agents/agent_config.yaml` to configure:

```yaml
global_settings:
  enforce_honesty_protocol: true
  require_validation_for_critical: true
  auto_apply_frameworks: true
  log_quality_metrics: true
```

### Per-Agent Configuration

Customize guardrails for specific agents:

```yaml
agents:
  my_agent:
    validation_triggers:
      - type: "csv_output"
        required: true
    quality_checks:
      - clarity
      - completeness
      - correctness
```

### Guardrail Rules

Edit `agents/guardrails/rules.yaml` to customize:

```yaml
honesty_protocol_rules:
  confidence_thresholds:
    certain: 0.9
    confident: 0.7
    uncertain: 0.5
    unknown: 0.0
```

---

## Testing & Quality Assurance

### Run Quality Checks Manually

```bash
# Check a CSV output
python scripts/quality_check.py \
  --output data.csv \
  --type csv_list \
  --task "Generate customer list" \
  --format markdown

# Check a code file
python scripts/quality_check.py \
  --output my_script.py \
  --type production_code \
  --format text
```

### Example Agent

See `agents/example_agent.py` for a complete working example demonstrating all frameworks.

Run it:
```bash
python agents/example_agent.py
```

---

## Best Practices

### DO:
✓ Apply PSL to every task
✓ Define outcomes before starting
✓ Validate all critical outputs
✓ Admit when you don't know
✓ Use Rocket 9 checklist
✓ Apply Ask×3 before delivering

### DON'T:
✗ Skip validation for critical outputs
✗ Fabricate information when uncertain
✗ Over-engineer simple solutions
✗ Ignore risks
✗ Deliver without quality checks

---

## Troubleshooting

**Q: Validation keeps failing - what should I do?**

A: Review the validation report's issues section. Address each issue and re-validate.

**Q: When should I apply 5-Day Sprint?**

A: For complex multi-step tasks that require planning. Simple tasks don't need it.

**Q: Can I disable certain guardrails?**

A: Yes, edit `agents/agent_config.yaml` but this is not recommended for production.

**Q: How do I add custom validation rules?**

A: Edit `agents/validators/validation_agent.py` and add your custom checks.

---

## References

- System Prompt Template: `prompts/system_prompt_template.md`
- Agent Configuration: `agents/agent_config.yaml`
- Validation Agent: `agents/validators/validation_agent.py`
- Guardrail Enforcement: `agents/guardrails/enforcement.py`
- Guardrail Rules: `agents/guardrails/rules.yaml`
- Quality Checker: `scripts/quality_check.py`
- Example Agent: `agents/example_agent.py`

---

**Remember**: Quality over speed. Accuracy over assumptions. Honesty over false confidence.
