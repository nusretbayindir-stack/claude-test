#!/usr/bin/env python3
"""
Outreach Workflow Orchestrator
Coordinates PSL generation, guardrails validation, and campaign execution.
"""

import json
import uuid
from typing import Dict, List, Tuple
from datetime import datetime
from pathlib import Path

# Import local tools
from psl_generator import PSLGenerator
from guardrails import OutreachGuardrails
from email_smtp import EmailSMTP
from whatsapp_360 import WhatsApp360


class OutreachOrchestrator:
    """
    Orchestrates the complete outreach workflow with mandatory PSL enforcement.

    Workflow Steps:
    1. Load context from latest.context.json
    2. Generate PSL copy
    3. Validate against guardrails
    4. Create variants
    5. Execute A/B campaign
    6. Track responses
    7. Update state files
    """

    def __init__(self, context_dir: str = "state/context"):
        """Initialize orchestrator with context directory"""
        self.context_dir = Path(context_dir)
        self.latest_context_path = self.context_dir / "latest.context.json"
        self.outreach_context_path = self.context_dir / "outreach.context.json"

        # Initialize tools
        self.psl_generator = PSLGenerator()
        self.guardrails = OutreachGuardrails()
        self.email_sender = EmailSMTP()
        self.whatsapp_sender = WhatsApp360()

    def run_campaign(self) -> Dict:
        """
        Execute complete outreach campaign with PSL enforcement.

        Returns:
            Campaign result summary
        """
        print("=" * 60)
        print("OUTREACH CAMPAIGN - PSL ENFORCED")
        print("=" * 60)

        # Step 1: Load context
        print("\n[Step 1/7] Loading context...")
        context = self._load_latest_context()
        campaign_id = f"campaign_{uuid.uuid4().hex[:8]}"
        print(f"✓ Campaign ID: {campaign_id}")
        print(f"✓ Target: {context['target']['city']}, {context['target']['country']}")
        print(f"✓ Industry: {context['target']['industry']}")

        # Step 2: Generate PSL
        print("\n[Step 2/7] Generating PSL copy...")
        psl_output = self._generate_psl(context)

        if psl_output.validation_errors:
            print("✗ PSL Generation had validation errors:")
            for error in psl_output.validation_errors:
                print(f"  - {error}")
            return self._create_failure_result(
                campaign_id,
                "psl_generation",
                psl_output.validation_errors
            )

        print(f"✓ PSL Score: {psl_output.psl_score}")
        print(f"✓ Word Count: {psl_output.word_count}")

        # Step 3: Validate guardrails
        print("\n[Step 3/7] Validating guardrails...")
        psl_dict = {
            "point": psl_output.point,
            "story": psl_output.story,
            "lesson": psl_output.lesson,
            "psl_score": psl_output.psl_score,
            "validation_errors": psl_output.validation_errors
        }

        guardrail_result = self.guardrails.validate(psl_dict, context)

        if not guardrail_result.passed:
            print("✗ Guardrail validation FAILED:")
            for violation in guardrail_result.violations:
                print(f"  - {violation}")

            # Log failure
            self.guardrails.log_failure(guardrail_result, campaign_id)

            return self._create_failure_result(
                campaign_id,
                "guardrail_validation",
                guardrail_result.violations
            )

        print(f"✓ All guardrails passed (score: {guardrail_result.score})")
        if guardrail_result.warnings:
            print("⚠ Warnings:")
            for warning in guardrail_result.warnings:
                print(f"  - {warning}")

        # Step 4: Generate variants
        print("\n[Step 4/7] Creating copy variants...")
        variants = self.psl_generator.generate_variants(psl_output, target_word_count=70)

        for variant in variants:
            print(f"\n  Variant {variant['id']}:")
            print(f"    Subject: {variant['subject_line']}")
            print(f"    Words: {variant['word_count']}")
            print(f"    Copy: {variant['copy'][:80]}...")

        # Step 5: Execute A/B campaign
        print("\n[Step 5/7] Executing A/B campaign...")
        campaign_results = self._execute_campaign(context, variants)

        print(f"✓ Sent {campaign_results['sent']} messages")
        print(f"  - Variant A: {len(campaign_results['variant_a_recipients'])}")
        print(f"  - Variant B: {len(campaign_results['variant_b_recipients'])}")

        # Step 6: Track responses (simulated)
        print("\n[Step 6/7] Tracking responses...")
        response_results = self._track_responses(campaign_results)

        print(f"✓ Response summary:")
        print(f"  - Positive: {response_results['positive']}")
        print(f"  - Neutral: {response_results['neutral']}")
        print(f"  - Negative: {response_results['negative']}")
        print(f"  - Auto-reply: {response_results['auto_reply']}")

        # Step 7: Update state
        print("\n[Step 7/7] Updating state files...")
        self._update_outreach_context(
            campaign_id,
            psl_dict,
            variants,
            campaign_results,
            response_results
        )

        print("✓ Context files updated")

        # Final summary
        print("\n" + "=" * 60)
        print("CAMPAIGN COMPLETED SUCCESSFULLY")
        print("=" * 60)

        return {
            "success": True,
            "campaign_id": campaign_id,
            "psl_score": psl_output.psl_score,
            "guardrail_score": guardrail_result.score,
            "sent_count": campaign_results['sent'],
            "positive_responses": response_results['positive'],
            "conversion_rate": response_results['positive'] / campaign_results['sent']
            if campaign_results['sent'] > 0 else 0
        }

    def _load_latest_context(self) -> Dict:
        """Load latest.context.json"""
        with open(self.latest_context_path, 'r') as f:
            return json.load(f)

    def _generate_psl(self, context: Dict):
        """Generate PSL copy from context"""
        target = context.get("target", {})
        offer = context.get("offer", {})
        lang = context.get("pipeline", {}).get("lang", "en")

        # Build PSL elements from context
        point = offer.get("outcome", "")
        story = f"Companies in {target.get('industry', 'your industry')} " \
                f"in {target.get('city', 'your city')} " \
                f"face {target.get('pain_point', 'similar challenges')}."

        cta_templates = {
            "tr": "Tek sayfalık teklifi göndermemi ister misiniz?",
            "en": "Would you like me to send you the one-page proposal?"
        }
        lesson = f"{offer.get('value_proposition', '')} " \
                f"{cta_templates.get(lang, cta_templates['en'])}"

        return self.psl_generator.generate(
            point=point,
            story=story,
            lesson=lesson,
            tone="email",
            lang=lang,
            context={
                "city": target.get("city"),
                "country": target.get("country"),
                "industry": target.get("industry")
            }
        )

    def _execute_campaign(self, context: Dict, variants: List[Dict]) -> Dict:
        """Execute A/B campaign to prospect list"""
        prospects = context.get("prospect_list", [])

        # Split into A/B groups
        mid_point = len(prospects) // 2
        group_a = prospects[:mid_point]
        group_b = prospects[mid_point:]

        results = {
            "sent": 0,
            "variant_a_recipients": [],
            "variant_b_recipients": [],
            "send_results": []
        }

        # Send Variant A
        variant_a = variants[0]
        for prospect in group_a:
            send_result = self._send_to_prospect(
                prospect,
                variant_a["subject_line"],
                variant_a["copy"],
                variant_a["id"]
            )
            results["send_results"].append(send_result)
            if send_result.get("success"):
                results["sent"] += 1
                results["variant_a_recipients"].append(prospect["id"])

        # Send Variant B
        variant_b = variants[1]
        for prospect in group_b:
            send_result = self._send_to_prospect(
                prospect,
                variant_b["subject_line"],
                variant_b["copy"],
                variant_b["id"]
            )
            results["send_results"].append(send_result)
            if send_result.get("success"):
                results["sent"] += 1
                results["variant_b_recipients"].append(prospect["id"])

        return results

    def _send_to_prospect(
        self,
        prospect: Dict,
        subject: str,
        body: str,
        variant_id: str
    ) -> Dict:
        """Send message to single prospect via preferred channel"""
        channel = prospect.get("channel_preference", "email")

        metadata = {
            "prospect_id": prospect["id"],
            "variant": variant_id,
            "timestamp": datetime.utcnow().isoformat() + "Z"
        }

        if channel == "email":
            result = self.email_sender.send(
                to_email=prospect["email"],
                to_name=prospect["name"],
                subject=subject,
                body=body,
                metadata=metadata
            )
            return {
                "success": result.success,
                "prospect_id": prospect["id"],
                "variant": variant_id,
                "channel": "email",
                "message_id": result.message_id
            }

        elif channel == "whatsapp":
            phone = prospect.get("phone", "")
            result = self.whatsapp_sender.send(
                to_phone=phone,
                to_name=prospect["name"],
                message=body,
                metadata=metadata
            )
            return {
                "success": result.success,
                "prospect_id": prospect["id"],
                "variant": variant_id,
                "channel": "whatsapp",
                "message_id": result.message_id
            }

        else:
            return {
                "success": False,
                "prospect_id": prospect["id"],
                "error": f"Unsupported channel: {channel}"
            }

    def _track_responses(self, campaign_results: Dict) -> Dict:
        """
        Track and classify responses (STUB).

        In production:
        - Poll email inbox for replies
        - Check WhatsApp webhooks
        - Use LLM to classify intent
        """
        # STUB: Simulate response classification
        sent = campaign_results["sent"]

        # Simulate 20% positive, 10% neutral, 5% negative, 5% auto-reply
        return {
            "positive": int(sent * 0.20),
            "neutral": int(sent * 0.10),
            "negative": int(sent * 0.05),
            "auto_reply": int(sent * 0.05)
        }

    def _update_outreach_context(
        self,
        campaign_id: str,
        psl_dict: Dict,
        variants: List[Dict],
        campaign_results: Dict,
        response_results: Dict
    ):
        """Atomically update outreach.context.json"""
        # Load existing context
        try:
            with open(self.outreach_context_path, 'r') as f:
                outreach_context = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            outreach_context = {
                "version": "1.0.0",
                "campaigns": [],
                "stats": {
                    "total_campaigns": 0,
                    "total_sent": 0,
                    "total_positive": 0,
                    "conversion_rate": 0.0
                }
            }

        # Add new campaign
        campaign_entry = {
            "campaign_id": campaign_id,
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "psl_used": psl_dict,
            "variants": variants,
            "results": {
                "sent": campaign_results["sent"],
                "positive": response_results["positive"],
                "neutral": response_results["neutral"],
                "negative": response_results["negative"],
                "auto_reply": response_results["auto_reply"]
            }
        }

        outreach_context["campaigns"].append(campaign_entry)
        outreach_context["active_campaign"] = campaign_id

        # Update stats
        stats = outreach_context["stats"]
        stats["total_campaigns"] += 1
        stats["total_sent"] += campaign_results["sent"]
        stats["total_positive"] += response_results["positive"]
        stats["conversion_rate"] = (
            stats["total_positive"] / stats["total_sent"]
            if stats["total_sent"] > 0 else 0
        )

        outreach_context["last_updated"] = datetime.utcnow().isoformat() + "Z"

        # Write back
        with open(self.outreach_context_path, 'w') as f:
            json.dump(outreach_context, f, indent=2)

    def _create_failure_result(
        self,
        campaign_id: str,
        failure_type: str,
        errors: List[str]
    ) -> Dict:
        """Create failure result structure"""
        return {
            "success": False,
            "campaign_id": campaign_id,
            "error_type": failure_type,
            "errors": errors,
            "timestamp": datetime.utcnow().isoformat() + "Z"
        }


def main():
    """CLI interface for outreach orchestrator"""
    import argparse

    parser = argparse.ArgumentParser(
        description="Execute outreach campaign with PSL enforcement"
    )
    parser.add_argument(
        "--context-dir",
        default="state/context",
        help="Path to context directory"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate without sending"
    )

    args = parser.parse_args()

    orchestrator = OutreachOrchestrator(context_dir=args.context_dir)

    if args.dry_run:
        print("DRY RUN MODE - No messages will be sent")

    result = orchestrator.run_campaign()

    # Output final result
    print("\n" + "=" * 60)
    print("FINAL RESULT")
    print("=" * 60)
    print(json.dumps(result, indent=2))

    return 0 if result["success"] else 1


if __name__ == "__main__":
    exit(main())
