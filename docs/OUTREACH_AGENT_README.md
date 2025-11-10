# Outreach Agent - PSL Integration

Complete implementation of the Outreach Agent with mandatory PSL (Point-Story-Lesson) framework enforcement.

## Overview

The Outreach Agent generates outcome-driven outreach campaigns using the PSL methodology. It enforces strict guardrails to ensure quality and compliance before sending any messages.

### Key Features

- **Mandatory PSL Generation**: All outreach must use Point-Story-Lesson framework
- **Guardrails Validation**: Multi-layered quality checks before sending
- **A/B Testing**: Automatic variant generation and split testing
- **Multi-Channel**: Email (SMTP) and WhatsApp (360Dialog) support
- **Response Tracking**: Intent classification and handoff to booking agent
- **Atomic State Management**: Safe concurrent updates to context files

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Outreach Agent                           │
│                 (agents/outreach.agent.yml)                 │
└─────────────────────────────────────────────────────────────┘
                             │
          ┌──────────────────┼──────────────────┐
          │                  │                  │
    ┌─────▼─────┐    ┌──────▼──────┐    ┌─────▼─────┐
    │   PSL     │    │ Guardrails  │    │  Channel  │
    │ Generator │    │ Validation  │    │  Senders  │
    └───────────┘    └─────────────┘    └───────────┘
          │                  │                  │
          └──────────────────┼──────────────────┘
                             │
                    ┌────────▼────────┐
                    │  Orchestrator   │
                    │  (Coordinator)  │
                    └─────────────────┘
```

## File Structure

```
claude-test/
├── agents/
│   └── outreach.agent.yml          # Agent configuration
├── tools/
│   ├── psl_generator.py            # PSL copy generator
│   ├── guardrails.py               # Validation rules
│   ├── email_smtp.py               # Email sender
│   ├── whatsapp_360.py             # WhatsApp sender
│   └── outreach_orchestrator.py    # Main workflow
├── state/context/
│   ├── latest.context.json         # Input context
│   ├── outreach.context.json       # Campaign history
│   └── schema.json                 # JSON schemas
└── docs/
    └── OUTREACH_AGENT_README.md    # This file
```

## Quick Start

### 1. Prepare Context

Edit `state/context/latest.context.json` with your campaign details:

```json
{
  "target": {
    "city": "Istanbul",
    "country": "Turkey",
    "industry": "E-commerce",
    "pain_point": "High cart abandonment rate",
    "target_count": 20
  },
  "offer": {
    "outcome": "Reduce cart abandonment by 45% in 60 days"
  },
  "prospect_list": [
    {
      "id": "p001",
      "name": "John Doe",
      "email": "john@example.com",
      "channel_preference": "email"
    }
  ]
}
```

### 2. Run Campaign

```bash
# Full campaign execution
python tools/outreach_orchestrator.py

# Dry run (validation only)
python tools/outreach_orchestrator.py --dry-run
```

### 3. Check Results

Results are saved to `state/context/outreach.context.json`:

```json
{
  "campaigns": [
    {
      "campaign_id": "campaign_abc123",
      "psl_used": {
        "point": "...",
        "story": "...",
        "lesson": "...",
        "psl_score": 0.95
      },
      "results": {
        "sent": 20,
        "positive": 4,
        "conversion_rate": 0.20
      }
    }
  ]
}
```

## PSL Framework

### What is PSL?

**Point-Story-Lesson** is an outcome-first copywriting framework:

1. **Point**: Start with the result/outcome (not the process)
2. **Story**: Provide industry-specific proof or case study
3. **Lesson**: End with clear call-to-action question

### Example PSL

**BAD (Process-first):**
> We help e-commerce companies improve their checkout process...

**GOOD (Outcome-first):**

- **Point**: E-commerce companies in Istanbul reduce cart abandonment by 45% in 60 days with 1-click checkout optimization.
- **Story**: TechMart Turkey increased completed purchases by 52% after simplifying their payment flow—without changing their payment infrastructure.
- **Lesson**: Companies that optimize checkout see results in weeks, not months. Tek sayfalık teklifi göndermemi ister misiniz?

### PSL Score

The PSL generator calculates a quality score (0-1):

- **0.4**: All three elements present
- **0.2**: Point is outcome-first
- **0.2**: Story has specifics (industry/city/numbers)
- **0.1**: Lesson has clear CTA
- **0.1**: Personalization present

Minimum acceptable score: **0.8**

## Guardrails

### Mandatory Checks

Before sending, all campaigns must pass:

1. **PSL Completeness**
   - ✓ Point is present and outcome-first
   - ✓ Story includes industry or city
   - ✓ Lesson ends with CTA question

2. **Content Quality**
   - ✓ PSL score ≥ 0.8
   - ✓ Word count ≤ 70 per variant
   - ✓ Personalization tokens filled

3. **Spam Prevention**
   - ✗ No spam trigger words (FREE, GUARANTEE, etc.)
   - ✗ Max 1 exclamation mark
   - ✗ No all-caps words

4. **Rate Limiting**
   - Max 50 sends/hour
   - Max 200 sends/day
   - Min 2s delay between sends

### Failure Handling

If any guardrail fails:
1. Campaign is **STOPPED** immediately
2. Failure is logged to `state/context/guardrail_failures.json`
3. User is notified with specific violations
4. **NO MESSAGES ARE SENT**

## Usage Examples

### Example 1: Generate PSL Only

```bash
python tools/psl_generator.py \
  --point "Reduce operational costs by 40% in 90 days" \
  --story "Manufacturing companies in Berlin cut overhead by €200K annually" \
  --lesson "Would you like me to send you the one-page proposal?" \
  --tone email \
  --lang en \
  --context '{"city":"Berlin","industry":"Manufacturing"}' \
  --variants
```

Output:
```json
{
  "point": "Reduce operational costs by 40% in 90 days",
  "psl_score": 0.9,
  "word_count": 45,
  "validation_errors": [],
  "variants": [
    {
      "id": "A",
      "copy": "...",
      "subject_line": "Reduce operational costs by 40%?"
    }
  ]
}
```

### Example 2: Validate Guardrails

```bash
python tools/guardrails.py \
  --psl psl_output.json \
  --context state/context/latest.context.json \
  --log-failures
```

Output:
```json
{
  "passed": true,
  "violations": [],
  "warnings": ["Consider removing exclamation mark"],
  "score": 0.95,
  "details": {
    "psl_score": 0.9,
    "spam_triggers_found": [],
    "personalization_tokens": ["city", "industry"]
  }
}
```

### Example 3: Full Campaign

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
✓ Target: Istanbul, Turkey
✓ Industry: E-commerce

[Step 2/7] Generating PSL copy...
✓ PSL Score: 0.95
✓ Word Count: 62

[Step 3/7] Validating guardrails...
✓ All guardrails passed (score: 0.98)

[Step 4/7] Creating copy variants...
  Variant A:
    Subject: Reduce cart abandonment by 45%?
    Words: 68
    Copy: E-commerce companies in Istanbul reduce cart abandonment by 45% in...

[Step 5/7] Executing A/B campaign...
✓ Sent 20 messages
  - Variant A: 10
  - Variant B: 10

[Step 6/7] Tracking responses...
✓ Response summary:
  - Positive: 4
  - Neutral: 2
  - Negative: 1
  - Auto-reply: 1

[Step 7/7] Updating state files...
✓ Context files updated

============================================================
CAMPAIGN COMPLETED SUCCESSFULLY
============================================================
```

## Configuration

### Agent Config (agents/outreach.agent.yml)

Key settings:

```yaml
guardrails:
  mandatory_psl_elements:
    - point: "Must start with outcome/result"
    - story: "Must include industry or city proof"
    - lesson: "Must end with clear CTA"

  content_validation:
    min_psl_score: 0.8
    max_word_count: 70
    require_cta: true

  spam_prevention:
    blacklist_keywords: ["FREE", "GUARANTEE", ...]
    max_exclamation_marks: 1

  rate_limiting:
    max_sends_per_hour: 50
    max_sends_per_day: 200
```

### Channel Config

**Email SMTP** (tools/email_smtp.py):
```python
config = {
    "smtp_host": "smtp.gmail.com",
    "smtp_port": 587,
    "smtp_user": "your-email@gmail.com",
    "smtp_password": "***"
}
```

**WhatsApp 360Dialog** (tools/whatsapp_360.py):
```python
config = {
    "api_key": "your-360dialog-api-key",
    "phone_number_id": "123456789"
}
```

## Response Tracking & Handoff

### Intent Classification

Responses are classified as:

- **POSITIVE**: Interest, meeting request, questions about offer
- **NEUTRAL**: Acknowledgment, "maybe later", info request
- **NEGATIVE**: Not interested, unsubscribe, complaint
- **AUTO_REPLY**: Out of office, automated response

### Handoff to Booking Agent

For POSITIVE responses, the agent passes context to booking:

```json
{
  "prospect_id": "p001",
  "reply_text": "Yes, please send the proposal",
  "variant_used": "A",
  "original_psl": {
    "point": "...",
    "story": "...",
    "lesson": "..."
  }
}
```

## Troubleshooting

### Campaign Fails at PSL Generation

**Symptom**: Validation errors from PSL generator

**Solution**:
1. Check that `offer.outcome` in latest.context.json is outcome-first
2. Ensure it starts with result, not process ("We help...")
3. Include specific numbers or timeframes

### Campaign Fails at Guardrails

**Symptom**: "Guardrail validation FAILED"

**Solution**:
1. Check `state/context/guardrail_failures.json` for details
2. Common issues:
   - Missing personalization (add city/industry to copy)
   - PSL score too low (improve point/story specificity)
   - Spam trigger words (remove FREE, GUARANTEE, etc.)

### No Messages Sent

**Symptom**: Campaign completes but sent count = 0

**Solution**:
1. Verify `prospect_list` in latest.context.json has valid emails
2. Check channel preference matches available channels
3. Review send logs for errors

## Production Deployment

### Before Going Live

1. **Replace STUB implementations**:
   - [ ] email_smtp.py: Add real SMTP integration
   - [ ] whatsapp_360.py: Add 360Dialog API calls
   - [ ] Response tracking: Implement webhook handlers

2. **Set up monitoring**:
   - [ ] Log all sends to database
   - [ ] Track bounce rates and complaints
   - [ ] Monitor guardrail failure rate

3. **Compliance**:
   - [ ] Add unsubscribe links to emails
   - [ ] Implement opt-out handling
   - [ ] GDPR/privacy policy compliance
   - [ ] WhatsApp template approval (if required)

4. **Testing**:
   - [ ] Run dry-run campaigns with test data
   - [ ] Verify A/B split is balanced
   - [ ] Test guardrail enforcement
   - [ ] Validate state file updates

## API Reference

### PSLGenerator.generate()

```python
def generate(
    point: str,           # Outcome-first value prop
    story: str,           # Industry/city proof
    lesson: str,          # CTA with next step
    tone: str = "email",  # "email" or "linkedin"
    lang: str = "en",     # Language code
    context: Dict = None  # Additional context
) -> PSLOutput
```

### OutreachGuardrails.validate()

```python
def validate(
    psl_output: Dict,         # PSL generator output
    context: Dict,            # Campaign context
    copy_variants: List[Dict] # Optional variants
) -> GuardrailResult
```

### OutreachOrchestrator.run_campaign()

```python
def run_campaign() -> Dict:
    """
    Execute complete campaign workflow.
    Returns: {
        "success": bool,
        "campaign_id": str,
        "sent_count": int,
        "positive_responses": int,
        "conversion_rate": float
    }
    """
```

## License

Internal use only. Not for redistribution.

## Support

For issues or questions:
1. Check this documentation
2. Review `state/context/guardrail_failures.json`
3. Run with `--dry-run` to debug
4. Contact engineering team

---

**Last Updated**: 2025-11-10
**Version**: 1.0.0
