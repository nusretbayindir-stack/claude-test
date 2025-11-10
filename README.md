# Agent System with Guardrails & Quality Checks

A comprehensive agent framework with built-in quality assurance, guardrails, and validation systems.

## Overview

This system ensures every agent output meets high quality standards through:

- **9 Quality Frameworks** built into every agent
- **Automatic Validation** for critical outputs
- **Honesty Protocol** for transparent uncertainty handling
- **Risk Mitigation** before executing dangerous operations
- **Comprehensive Quality Checks** using Rocket 9 framework

## Quick Start

### 1. Run the Example Agent

```bash
python agents/example_agent.py
```

This demonstrates all frameworks in action with a CSV generation task.

### 2. Use Quality Checker

```bash
python scripts/quality_check.py \
  --output "Name,Email\nJohn,john@test.com" \
  --type csv_list \
  --format text
```

### 3. Create Your Own Agent

```python
from agents.guardrails.enforcement import GuardrailEnforcement
from agents.validators.validation_agent import trigger_validation

class MyAgent:
    def __init__(self):
        self.guardrails = GuardrailEnforcement()

    def process(self, task):
        # Apply PSL
        psl = self.guardrails.apply_psl(task)

        # Define outcome
        outcome = self.guardrails.apply_outcome_first(task)

        # Execute task
        output = self.execute(task)

        # Validate if critical
        result = trigger_validation(output, "csv_list")

        return output if result["passed"] else None
```

## Core Features

### Quality Frameworks

1. **PSL (Problem-Solution-Learn)** - Structured thinking
2. **Outcome-First** - Define success upfront
3. **Scarcity Mindset** - Efficient resource usage
4. **Risk Reversal** - Anticipate and mitigate risks
5. **5-Day Sprint** - Complex task methodology
6. **Rocket 9** - 9-point quality checklist
7. **Ask×3** - Triple-check protocol
8. **BAMF** - Master facilitation principles
9. **Honesty Protocol** - Transparent uncertainty handling

### Validation Agent

Automatically triggered for:
- CSV/Excel exports
- PDF/Markdown quotes and proposals
- Proof packages
- Financial calculations
- Legal documents
- Production code
- Data migrations

### Quality Scoring

Outputs receive a 0-100 quality score based on:
- Validation results (60% weight)
- Rocket 9 checks (40% weight)

**Minimum passing score**: 70/100

## Project Structure

```
claude-test/
├── agents/                      # Agent implementations
│   ├── agent_config.yaml        # Agent configurations
│   ├── example_agent.py         # Example implementation
│   ├── guardrails/              # Guardrail enforcement
│   │   ├── enforcement.py       # Framework implementations
│   │   └── rules.yaml           # Guardrail rules
│   └── validators/              # Validation system
│       └── validation_agent.py  # Validation agent
├── prompts/                     # System prompts
│   └── system_prompt_template.md # Prompt template with all frameworks
├── scripts/                     # Utility scripts
│   └── quality_check.py         # Quality checker CLI
├── docs/                        # Documentation
│   └── GUARDRAILS.md           # Comprehensive framework docs
└── README.md                    # This file
```

## Frameworks Explained

### PSL (Problem-Solution-Learn)

Every task analyzed through three lenses:
1. **Problem**: What is the exact issue?
2. **Solution**: What specific action solves it?
3. **Learn**: What can be improved next time?

### Outcome-First Thinking

Before starting any task:
- Define desired outcome
- Set success criteria
- Describe what "done" looks like

### Rocket 9 Quality Checklist

Every output checked for:
1. Clarity
2. Completeness
3. Correctness
4. Consistency
5. Conciseness
6. Context
7. Compliance
8. Creativity
9. Confirmation

### Honesty Protocol

Confidence levels clearly marked:
- ✓ (≥90%) - Known with certainty
- ~ (≥70%) - Reasonably confident
- ? (≥50%) - Uncertain
- ✗ (<50%) - Don't know

**Never fabricate. Always admit uncertainty.**

## Usage Examples

### Check CSV Output

```bash
python scripts/quality_check.py \
  --output customer_data.csv \
  --type csv_list \
  --task "Export customer list" \
  --format markdown
```

### Validate PDF Quote

```python
from agents.validators.validation_agent import trigger_validation

result = trigger_validation(
    pdf_content,
    "pdf_quote",
    context={"required_sections": ["title", "items", "total"]}
)

if result["passed"]:
    print(f"Quality Score: {result['score']}/100")
else:
    print("Issues found:")
    for issue in result["issues"]:
        print(f"  - {issue['message']}")
```

### Apply Risk Reversal

```python
from agents.guardrails.enforcement import GuardrailEnforcement

guardrails = GuardrailEnforcement()
risks = guardrails.apply_risk_reversal(
    "Delete old customer records from database"
)

print("Identified Risks:")
for risk in risks.potential_risks:
    print(f"  - {risk}")
    print(f"    Mitigation: {risks.mitigation_strategies[risk]}")
```

## Configuration

### Enable/Disable Frameworks

Edit `agents/agent_config.yaml`:

```yaml
base_agent_config:
  guardrails_enabled: true
  validation_required: true
  frameworks:
    - PSL
    - Outcome-first
    - Rocket 9
    # ... etc
```

### Customize Validation Rules

Edit `agents/guardrails/rules.yaml`:

```yaml
validation_trigger_rules:
  critical_outputs:
    - type: "csv_list"
      require_validation: true
    # Add your own types
```

### Set Quality Thresholds

```yaml
rocket9_rules:
  minimum_score: 80  # Require 80/100 to pass
```

## Development

### Adding a New Agent

1. Create agent class in `agents/`
2. Load system prompt template
3. Apply guardrails in `process()` method
4. Trigger validation for critical outputs
5. See `agents/example_agent.py` for template

### Adding Custom Validation

1. Edit `agents/validators/validation_agent.py`
2. Add new `_validate_*()` method
3. Update `validate()` to call your method
4. Add output type to `OutputType` enum

### Testing

```bash
# Run example agent
python agents/example_agent.py

# Test quality checker
python scripts/quality_check.py --output test.csv --type csv_list

# Run validation tests
python -m pytest tests/  # (add tests as needed)
```

## Documentation

- **[Comprehensive Guardrails Guide](docs/GUARDRAILS.md)** - Full framework documentation
- **[System Prompt Template](prompts/system_prompt_template.md)** - Agent prompt template
- **[Agent Configuration](agents/agent_config.yaml)** - Configuration reference
- **[Validation Agent](agents/validators/validation_agent.py)** - Validation implementation
- **[Example Agent](agents/example_agent.py)** - Working example with all frameworks

## Best Practices

### DO:
- ✓ Apply PSL to every task
- ✓ Define outcomes before starting
- ✓ Validate all critical outputs
- ✓ Admit when uncertain
- ✓ Use Rocket 9 checklist
- ✓ Triple-check with Ask×3

### DON'T:
- ✗ Skip validation for critical outputs
- ✗ Fabricate information
- ✗ Over-engineer simple solutions
- ✗ Ignore potential risks
- ✗ Deliver without quality checks

## Contributing

1. Follow the existing code structure
2. Add tests for new validation rules
3. Update documentation
4. Ensure all quality checks pass

## License

[Add your license here]

## Support

For issues or questions:
- Review the [Guardrails Documentation](docs/GUARDRAILS.md)
- Check the [Example Agent](agents/example_agent.py)
- Run quality checks with `scripts/quality_check.py`

---

**Quality over speed. Accuracy over assumptions. Honesty over false confidence.**
