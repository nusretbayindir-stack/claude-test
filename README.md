# Outreach Agent - PSL Integration

AI-powered outreach campaign system with mandatory PSL (Point-Story-Lesson) framework enforcement.

## Overview

This project implements an intelligent outreach agent that generates outcome-driven campaigns using the PSL methodology. It enforces strict quality guardrails to ensure every message is personalized, compliant, and high-converting.

## Key Features

- **Mandatory PSL Framework**: Every outreach message must follow Point-Story-Lesson structure
- **Intelligent Guardrails**: Multi-layered validation prevents spam and low-quality copy
- **A/B Testing**: Automatic variant generation and performance tracking
- **Multi-Channel**: Email (SMTP) and WhatsApp (360Dialog) support
- **Response Classification**: AI-powered intent detection for reply handling
- **Atomic State Management**: Safe concurrent updates to campaign context

## Quick Start

### 1. Setup Context

```bash
# Edit campaign details
vi state/context/latest.context.json
```

Example context:
```json
{
  "target": {
    "city": "Istanbul",
    "country": "Turkey",
    "industry": "E-commerce",
    "pain_point": "High cart abandonment rate"
  },
  "offer": {
    "outcome": "Reduce cart abandonment by 45% in 60 days"
  },
  "prospect_list": [...]
}
```

### 2. Validate PSL Copy

```bash
./scripts/validate_psl.sh \
  "Reduce cart abandonment by 45% in 60 days" \
  "E-commerce companies in Istanbul increased purchases by 52%" \
  "Would you like me to send you the one-page proposal?"
```

### 3. Run Campaign

```bash
# Dry run (validation only)
./scripts/run_campaign.sh --dry-run

# Execute campaign
./scripts/run_campaign.sh
```

## Project Structure

```
claude-test/
├── agents/
│   └── outreach.agent.yml          # Agent configuration
├── tools/
│   ├── psl_generator.py            # PSL copy generation
│   ├── guardrails.py               # Validation rules
│   ├── email_smtp.py               # Email sender
│   ├── whatsapp_360.py             # WhatsApp sender
│   └── outreach_orchestrator.py    # Workflow coordinator
├── state/context/
│   ├── latest.context.json         # Input context
│   ├── outreach.context.json       # Campaign history
│   └── schema.json                 # JSON schemas
├── scripts/
│   ├── run_campaign.sh             # Campaign launcher
│   └── validate_psl.sh             # PSL validator
└── docs/
    └── OUTREACH_AGENT_README.md    # Full documentation
```

## PSL Framework

### What is PSL?

**Point-Story-Lesson** is an outcome-first copywriting framework:

1. **Point**: Start with the result/outcome (not the process)
   - ❌ "We help companies reduce costs"
   - ✅ "Reduce operational costs by 40% in 90 days"

2. **Story**: Industry-specific proof or case study
   - ✅ "Manufacturing companies in Berlin cut overhead by €200K annually"

3. **Lesson**: Clear call-to-action
   - ✅ "Would you like me to send you the one-page proposal?"

### PSL Quality Score

Minimum score required: **0.8/1.0**

Calculated based on:
- All elements present (0.4)
- Point is outcome-first (0.2)
- Story has specifics (0.2)
- Lesson has CTA (0.1)
- Personalization present (0.1)

## Guardrails

Before sending, campaigns must pass:

### ✅ Mandatory Checks

- PSL completeness (all 3 elements present)
- PSL score ≥ 0.8
- Word count ≤ 70 per variant
- Personalization tokens (city/industry) present
- Clear CTA question in lesson

### 🚫 Spam Prevention

- No trigger words (FREE, GUARANTEE, URGENT, etc.)
- Max 1 exclamation mark
- No all-caps words
- Rate limiting: 50/hour, 200/day

### Failure Behavior

If **ANY** guardrail fails:
1. Campaign stops immediately
2. Failure logged to `state/context/guardrail_failures.json`
3. User notified with specific violations
4. **NO MESSAGES ARE SENT**

## Usage Examples

### Example 1: Generate & Validate PSL

```bash
python tools/psl_generator.py \
  --point "Reduce cart abandonment by 45% in 60 days" \
  --story "TechMart Turkey increased completed purchases by 52%" \
  --lesson "Would you like the one-page proposal?" \
  --tone email \
  --lang en \
  --variants
```

### Example 2: Run Full Campaign

```bash
python tools/outreach_orchestrator.py
```

Output:
```
============================================================
OUTREACH CAMPAIGN - PSL ENFORCED
============================================================

[Step 1/7] Loading context...
✓ Campaign ID: campaign_a1b2c3d4

[Step 2/7] Generating PSL copy...
✓ PSL Score: 0.95

[Step 3/7] Validating guardrails...
✓ All guardrails passed

[Step 5/7] Executing A/B campaign...
✓ Sent 20 messages

[Step 7/7] Updating state files...
✓ Context files updated

CAMPAIGN COMPLETED SUCCESSFULLY
```

### Example 3: Check Campaign Results

```bash
cat state/context/outreach.context.json | python -m json.tool
```

```json
{
  "campaigns": [
    {
      "campaign_id": "campaign_a1b2c3d4",
      "psl_score": 0.95,
      "results": {
        "sent": 20,
        "positive": 4,
        "conversion_rate": 0.20
      }
    }
  ]
}
```

## Configuration

### Agent Settings

Edit `agents/outreach.agent.yml`:

```yaml
guardrails:
  content_validation:
    min_psl_score: 0.8      # Minimum quality score
    max_word_count: 70      # Max words per variant
    require_cta: true       # Mandate CTA question

  spam_prevention:
    max_exclamation_marks: 1
    blacklist_keywords: ["FREE", "GUARANTEE", ...]

  rate_limiting:
    max_sends_per_hour: 50
    max_sends_per_day: 200
```

### Channel Configuration

**Email SMTP**: Edit `tools/email_smtp.py`
```python
config = {
    "smtp_host": "smtp.gmail.com",
    "smtp_port": 587,
    "smtp_user": "outreach@example.com"
}
```

**WhatsApp 360Dialog**: Edit `tools/whatsapp_360.py`
```python
config = {
    "api_key": "your-api-key",
    "phone_number_id": "123456789"
}
```

## Response Tracking

Responses are automatically classified:

- **POSITIVE**: Interest, meeting request → Handoff to booking agent
- **NEUTRAL**: "Maybe later", info request → Follow-up sequence
- **NEGATIVE**: Not interested → Remove from list
- **AUTO_REPLY**: Out of office → Retry later

## Production Checklist

Before deploying:

- [ ] Replace STUB email/WhatsApp implementations with real APIs
- [ ] Set up response tracking webhooks
- [ ] Add unsubscribe links to emails
- [ ] Implement opt-out handling
- [ ] GDPR compliance review
- [ ] Monitor guardrail failure rates
- [ ] Test A/B split distribution

## Troubleshooting

### "PSL score too low"
→ Make point more outcome-specific with numbers/timeframes

### "Missing personalization"
→ Add city/industry mentions to story

### "Spam trigger detected"
→ Remove words like FREE, GUARANTEE, URGENT

### "No messages sent"
→ Check `prospect_list` has valid contact info

See full docs: `docs/OUTREACH_AGENT_README.md`

## Architecture

```
Latest Context → PSL Generator → Guardrails → Variants → A/B Send → Track Responses
     ↓               ↓              ↓           ↓          ↓            ↓
  Input JSON    Point/Story/   Validation   Copy A/B   Email/WA    Classify Intent
                 Lesson                     (≤70 words)            → Booking Handoff
```

## Documentation

- **Full Guide**: [docs/OUTREACH_AGENT_README.md](docs/OUTREACH_AGENT_README.md)
- **Agent Config**: [agents/outreach.agent.yml](agents/outreach.agent.yml)
- **Context Schema**: [state/context/schema.json](state/context/schema.json)

## License

Internal use only. Not for redistribution.

## Support

For issues:
1. Check `docs/OUTREACH_AGENT_README.md`
2. Review `state/context/guardrail_failures.json`
3. Run with `--dry-run` flag to debug

---

**Version**: 1.0.0
**Last Updated**: 2025-11-10
