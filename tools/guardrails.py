#!/usr/bin/env python3
"""
Guardrails Validation Module
Enforces content quality and compliance rules for outreach campaigns.
"""

import re
import json
from typing import Dict, List, Tuple
from dataclasses import dataclass, asdict
from datetime import datetime


@dataclass
class GuardrailResult:
    """Result of guardrail validation"""
    passed: bool
    violations: List[str]
    warnings: List[str]
    score: float
    details: Dict[str, any]


class OutreachGuardrails:
    """
    Enforces guardrails for outreach content before sending.

    Guardrail Categories:
    1. PSL Completeness - All three elements must be present
    2. Content Quality - Outcome-first, specific, actionable
    3. Spam Prevention - Avoid trigger words and patterns
    4. Personalization - City/industry tokens present
    5. Length Limits - Word count within bounds
    """

    def __init__(self, config_path: str = None):
        """Initialize with optional custom config"""
        self.config = self._load_config(config_path)

        # Spam trigger words (expanded list)
        self.spam_keywords = [
            "FREE", "GUARANTEE", "ACT NOW", "LIMITED TIME", "URGENT",
            "CLICK HERE", "BUY NOW", "WINNER", "CASH", "PRIZE",
            "SPECIAL PROMOTION", "ONCE IN A LIFETIME", "EXCLUSIVE DEAL",
            "CONGRATULATIONS", "YOU'VE BEEN SELECTED", "RISK FREE",
            "NO OBLIGATION", "APPLY NOW", "CALL NOW", "ORDER NOW",
            # Turkish equivalents
            "ÜCRETSİZ", "GARANTİ", "HEMEN", "SON ŞANS", "ACİL",
            "TIKLAYINIZ", "ŞIMDI ALIN", "KAZANAN", "PARA", "ÖDÜL"
        ]

        # Personalization tokens
        self.required_tokens = ["city", "industry"]

    def _load_config(self, config_path: str = None) -> Dict:
        """Load guardrails config or use defaults"""
        default_config = {
            "min_psl_score": 0.8,
            "max_word_count": 70,
            "max_exclamation_marks": 1,
            "max_all_caps_words": 0,
            "require_cta": True,
            "require_personalization": True
        }

        if config_path:
            try:
                with open(config_path, 'r') as f:
                    custom_config = json.load(f)
                    default_config.update(custom_config)
            except Exception:
                pass

        return default_config

    def validate(
        self,
        psl_output: Dict,
        context: Dict,
        copy_variants: List[Dict] = None
    ) -> GuardrailResult:
        """
        Validate PSL content against all guardrails.

        Args:
            psl_output: Output from PSL generator
            context: Campaign context (city, industry, etc.)
            copy_variants: Optional list of shortened variants

        Returns:
            GuardrailResult with pass/fail and detailed feedback
        """
        violations = []
        warnings = []
        details = {}

        # 1. PSL Completeness Check
        psl_check = self._check_psl_completeness(psl_output)
        if not psl_check[0]:
            violations.extend(psl_check[1])
        details["psl_completeness"] = psl_check[0]

        # 2. PSL Quality Score Check
        psl_score = psl_output.get("psl_score", 0.0)
        if psl_score < self.config["min_psl_score"]:
            violations.append(
                f"PSL score {psl_score} below minimum {self.config['min_psl_score']}"
            )
        details["psl_score"] = psl_score

        # 3. Validation Errors from PSL Generator
        if psl_output.get("validation_errors"):
            violations.extend(psl_output["validation_errors"])

        # 4. Spam Prevention Check
        full_copy = f"{psl_output['point']} {psl_output['story']} {psl_output['lesson']}"
        spam_check = self._check_spam_triggers(full_copy)
        if not spam_check[0]:
            violations.extend(spam_check[1])
        details["spam_triggers_found"] = spam_check[2]

        # 5. Personalization Check
        personalization_check = self._check_personalization(full_copy, context)
        if not personalization_check[0]:
            violations.append(personalization_check[1])
        details["personalization_tokens"] = personalization_check[2]

        # 6. CTA Presence Check
        if self.config["require_cta"]:
            cta_check = self._check_cta_presence(psl_output["lesson"])
            if not cta_check[0]:
                violations.append(cta_check[1])
            details["has_cta"] = cta_check[0]

        # 7. Word Count Check (if variants provided)
        if copy_variants:
            for variant in copy_variants:
                wc = variant.get("word_count", 0)
                if wc > self.config["max_word_count"]:
                    violations.append(
                        f"Variant {variant['id']} exceeds {self.config['max_word_count']} words ({wc})"
                    )

        # 8. Formatting Checks
        format_check = self._check_formatting(full_copy)
        if format_check[1]:  # Has warnings
            warnings.extend(format_check[1])
        details["formatting"] = format_check[2]

        # Calculate overall score
        total_checks = 6
        passed_checks = sum([
            psl_check[0],
            psl_score >= self.config["min_psl_score"],
            len(psl_output.get("validation_errors", [])) == 0,
            spam_check[0],
            personalization_check[0],
            cta_check[0] if self.config["require_cta"] else True
        ])
        overall_score = passed_checks / total_checks

        # Overall pass/fail
        passed = len(violations) == 0

        return GuardrailResult(
            passed=passed,
            violations=violations,
            warnings=warnings,
            score=overall_score,
            details=details
        )

    def _check_psl_completeness(self, psl_output: Dict) -> Tuple[bool, List[str]]:
        """Verify all PSL elements are present and non-empty"""
        violations = []

        required_fields = ["point", "story", "lesson"]
        for field in required_fields:
            if not psl_output.get(field) or len(psl_output[field].strip()) == 0:
                violations.append(f"PSL element '{field}' is missing or empty")

        return (len(violations) == 0, violations)

    def _check_spam_triggers(self, copy: str) -> Tuple[bool, List[str], List[str]]:
        """Check for spam trigger words"""
        violations = []
        found_triggers = []

        copy_upper = copy.upper()

        for keyword in self.spam_keywords:
            # Word boundary check
            pattern = r'\b' + re.escape(keyword) + r'\b'
            if re.search(pattern, copy_upper):
                found_triggers.append(keyword)

        if found_triggers:
            violations.append(
                f"Spam trigger words detected: {', '.join(found_triggers[:3])}"
            )

        return (len(violations) == 0, violations, found_triggers)

    def _check_personalization(
        self,
        copy: str,
        context: Dict
    ) -> Tuple[bool, str, List[str]]:
        """Verify personalization tokens are present"""
        copy_lower = copy.lower()
        found_tokens = []

        for token in self.required_tokens:
            value = context.get("target", {}).get(token) or context.get(token)
            if value and value.lower() in copy_lower:
                found_tokens.append(token)

        if len(found_tokens) < len(self.required_tokens):
            missing = set(self.required_tokens) - set(found_tokens)
            return (
                False,
                f"Missing personalization: {', '.join(missing)}",
                found_tokens
            )

        return (True, "", found_tokens)

    def _check_cta_presence(self, lesson: str) -> Tuple[bool, str]:
        """Verify CTA question is present"""
        # Look for question mark and action words
        has_question = "?" in lesson

        action_words = [
            "send", "share", "schedule", "book", "call",
            "gönder", "paylaş", "planla", "ara"
        ]

        has_action = any(word in lesson.lower() for word in action_words)

        if not (has_question and has_action):
            return (False, "Lesson must end with clear CTA question")

        return (True, "")

    def _check_formatting(self, copy: str) -> Tuple[bool, List[str], Dict]:
        """Check formatting issues (exclamation marks, caps, etc.)"""
        warnings = []
        details = {}

        # Count exclamation marks
        exclamation_count = copy.count("!")
        details["exclamation_marks"] = exclamation_count
        if exclamation_count > self.config["max_exclamation_marks"]:
            warnings.append(
                f"Too many exclamation marks ({exclamation_count}). "
                f"Limit to {self.config['max_exclamation_marks']}"
            )

        # Count all-caps words
        words = copy.split()
        all_caps_words = [w for w in words if w.isupper() and len(w) > 1]
        details["all_caps_words"] = len(all_caps_words)
        if len(all_caps_words) > self.config["max_all_caps_words"]:
            warnings.append(
                f"Avoid all-caps words. Found: {', '.join(all_caps_words[:3])}"
            )

        return (True, warnings, details)

    def log_failure(
        self,
        result: GuardrailResult,
        campaign_id: str,
        log_file: str = "state/context/guardrail_failures.json"
    ):
        """Log guardrail failure for analysis"""
        failure_entry = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "campaign_id": campaign_id,
            "passed": result.passed,
            "score": result.score,
            "violations": result.violations,
            "warnings": result.warnings,
            "details": result.details
        }

        try:
            # Read existing failures
            try:
                with open(log_file, 'r') as f:
                    failures = json.load(f)
            except (FileNotFoundError, json.JSONDecodeError):
                failures = []

            # Append new failure
            failures.append(failure_entry)

            # Write back
            with open(log_file, 'w') as f:
                json.dump(failures, f, indent=2)

        except Exception as e:
            print(f"Warning: Failed to log guardrail failure: {e}")


def main():
    """CLI interface for guardrail validation"""
    import argparse

    parser = argparse.ArgumentParser(description="Validate PSL content against guardrails")
    parser.add_argument("--psl", required=True, help="Path to PSL output JSON")
    parser.add_argument("--context", required=True, help="Path to context JSON")
    parser.add_argument("--variants", help="Path to variants JSON")
    parser.add_argument("--log-failures", action="store_true", help="Log failures to file")

    args = parser.parse_args()

    # Load inputs
    with open(args.psl, 'r') as f:
        psl_output = json.load(f)

    with open(args.context, 'r') as f:
        context = json.load(f)

    variants = None
    if args.variants:
        with open(args.variants, 'r') as f:
            variants = json.load(f)

    # Validate
    guardrails = OutreachGuardrails()
    result = guardrails.validate(psl_output, context, variants)

    # Output
    output = asdict(result)
    print(json.dumps(output, indent=2))

    # Log if requested
    if args.log_failures and not result.passed:
        guardrails.log_failure(result, "manual_validation")

    # Exit code
    return 0 if result.passed else 1


if __name__ == "__main__":
    exit(main())
