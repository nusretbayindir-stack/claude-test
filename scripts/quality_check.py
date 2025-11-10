#!/usr/bin/env python3
"""
Quality Check Utility

Runs comprehensive quality checks on agent outputs using all frameworks.
"""

import sys
import json
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from agents.validators.validation_agent import ValidationAgent, OutputType, trigger_validation
from agents.guardrails.enforcement import GuardrailEnforcement, apply_all_guardrails


class QualityChecker:
    """
    Comprehensive quality checker that applies all frameworks and guardrails.
    """

    def __init__(self):
        self.validation_agent = ValidationAgent()
        self.guardrail_enforcement = GuardrailEnforcement()

    def check_output(self, output: any, output_type: str,
                    task_description: str = "", context: dict = None) -> dict:
        """
        Run comprehensive quality check on output.

        Args:
            output: The output to check
            output_type: Type of output (csv_list, pdf_quote, etc.)
            task_description: Original task description
            context: Additional context

        Returns:
            Comprehensive quality report
        """
        context = context or {}
        report = {
            "status": "pass",
            "validation": {},
            "guardrails": {},
            "rocket9": {},
            "ask3": {},
            "overall_score": 0.0,
            "issues": [],
            "warnings": [],
            "recommendations": []
        }

        # 1. Run Validation Agent
        try:
            validation_result = trigger_validation(output, output_type, context)
            report["validation"] = validation_result

            if not validation_result["passed"]:
                report["status"] = "fail"
                report["issues"].extend(validation_result.get("issues", []))

            report["warnings"].extend(validation_result.get("warnings", []))

        except Exception as e:
            report["issues"].append({
                "severity": "error",
                "message": f"Validation failed: {str(e)}",
                "check": "Validation Agent"
            })
            report["status"] = "fail"

        # 2. Apply Guardrails (if task description provided)
        if task_description:
            try:
                guardrails = apply_all_guardrails(task_description, context)
                report["guardrails"] = {
                    "psl": {
                        "problem": guardrails["psl"].problem,
                        "solution": guardrails["psl"].solution,
                        "learn": guardrails["psl"].learn
                    },
                    "outcome_first": {
                        "desired_outcome": guardrails["outcome_first"].desired_outcome,
                        "success_criteria": guardrails["outcome_first"].success_criteria
                    },
                    "risk_reversal": {
                        "risks": guardrails["risk_reversal"].potential_risks,
                        "mitigations": guardrails["risk_reversal"].mitigation_strategies
                    }
                }
            except Exception as e:
                report["warnings"].append({
                    "message": f"Guardrail application warning: {str(e)}",
                    "check": "Guardrails"
                })

        # 3. Apply Rocket 9
        try:
            rocket9_results = self.guardrail_enforcement.apply_rocket9(output, context)
            report["rocket9"] = rocket9_results

            failed_checks = [k for k, v in rocket9_results.items() if not v]
            if failed_checks:
                report["warnings"].append({
                    "message": f"Rocket 9 checks failed: {', '.join(failed_checks)}",
                    "check": "Rocket 9"
                })
        except Exception as e:
            report["warnings"].append({
                "message": f"Rocket 9 check warning: {str(e)}",
                "check": "Rocket 9"
            })

        # 4. Apply Ask×3 (if task description provided)
        if task_description and isinstance(output, str):
            try:
                ask3_results = self.guardrail_enforcement.apply_ask3(output, task_description)
                report["ask3"] = ask3_results

                if not ask3_results.get("ask1_truly_answers", True):
                    report["warnings"].append({
                        "message": "Output may not fully answer the question",
                        "check": "Ask×3"
                    })
            except Exception as e:
                report["warnings"].append({
                    "message": f"Ask×3 check warning: {str(e)}",
                    "check": "Ask×3"
                })

        # 5. Calculate overall score
        validation_score = report["validation"].get("score", 0)
        rocket9_passed = sum(1 for v in report["rocket9"].values() if v)
        rocket9_score = (rocket9_passed / 9) * 100 if report["rocket9"] else 0

        report["overall_score"] = (validation_score * 0.6) + (rocket9_score * 0.4)

        # 6. Add recommendations
        if report["overall_score"] < 70:
            report["recommendations"].append("Output needs significant improvement")
        elif report["overall_score"] < 85:
            report["recommendations"].append("Output is acceptable but could be improved")
        else:
            report["recommendations"].append("Output meets quality standards")

        if len(report["issues"]) > 0:
            report["recommendations"].append("Address all critical issues before delivery")

        if len(report["warnings"]) > 3:
            report["recommendations"].append("Review and address warnings")

        return report

    def check_honesty(self, statement: str, confidence: float) -> dict:
        """
        Check if honesty protocol is being followed.

        Args:
            statement: The statement to check
            confidence: Confidence level (0.0 to 1.0)

        Returns:
            Honesty check result
        """
        honesty_result = self.guardrail_enforcement.apply_honesty_protocol(
            statement, confidence
        )

        return {
            "honesty_check": "passed" if confidence >= 0.7 or "don't know" in statement.lower() else "warning",
            "confidence": confidence,
            "certainty_level": honesty_result["certainty_level"],
            "recommendation": honesty_result["recommendation"],
            "should_be_honest": honesty_result["should_admit_uncertainty"]
        }

    def generate_report(self, check_result: dict, format: str = "json") -> str:
        """
        Generate quality check report.

        Args:
            check_result: Result from check_output()
            format: Output format (json, markdown, text)

        Returns:
            Formatted report
        """
        if format == "json":
            return json.dumps(check_result, indent=2)

        elif format == "markdown":
            md = "# Quality Check Report\n\n"
            md += f"## Overall Status: {check_result['status'].upper()}\n"
            md += f"## Overall Score: {check_result['overall_score']:.1f}/100\n\n"

            if check_result['issues']:
                md += "## Critical Issues\n\n"
                for issue in check_result['issues']:
                    md += f"- **{issue.get('severity', 'error').upper()}**: {issue.get('message', 'N/A')} ({issue.get('check', 'N/A')})\n"
                md += "\n"

            if check_result['warnings']:
                md += "## Warnings\n\n"
                for warning in check_result['warnings']:
                    md += f"- {warning.get('message', 'N/A')} ({warning.get('check', 'N/A')})\n"
                md += "\n"

            if check_result['rocket9']:
                md += "## Rocket 9 Checklist\n\n"
                for check, passed in check_result['rocket9'].items():
                    status = "✓" if passed else "✗"
                    md += f"- {status} {check.title()}\n"
                md += "\n"

            if check_result['recommendations']:
                md += "## Recommendations\n\n"
                for rec in check_result['recommendations']:
                    md += f"- {rec}\n"

            return md

        else:  # text
            lines = []
            lines.append("=" * 60)
            lines.append("QUALITY CHECK REPORT")
            lines.append("=" * 60)
            lines.append(f"Status: {check_result['status'].upper()}")
            lines.append(f"Overall Score: {check_result['overall_score']:.1f}/100")
            lines.append("=" * 60)

            if check_result['issues']:
                lines.append("\nCRITICAL ISSUES:")
                for issue in check_result['issues']:
                    lines.append(f"  - {issue.get('message', 'N/A')}")

            if check_result['warnings']:
                lines.append("\nWARNINGS:")
                for warning in check_result['warnings']:
                    lines.append(f"  - {warning.get('message', 'N/A')}")

            if check_result['recommendations']:
                lines.append("\nRECOMMENDATIONS:")
                for rec in check_result['recommendations']:
                    lines.append(f"  - {rec}")

            lines.append("\n" + "=" * 60)
            return "\n".join(lines)


def main():
    """
    Command-line interface for quality checker.
    """
    import argparse

    parser = argparse.ArgumentParser(description="Run quality checks on agent outputs")
    parser.add_argument("--output", required=True, help="Output to check (text or file path)")
    parser.add_argument("--type", required=True, help="Output type (csv_list, pdf_quote, etc.)")
    parser.add_argument("--task", help="Original task description")
    parser.add_argument("--format", default="text", choices=["json", "markdown", "text"],
                       help="Report format")

    args = parser.parse_args()

    # Load output
    output_path = Path(args.output)
    if output_path.exists():
        output = output_path.read_text()
    else:
        output = args.output

    # Run check
    checker = QualityChecker()
    result = checker.check_output(
        output=output,
        output_type=args.type,
        task_description=args.task or ""
    )

    # Generate report
    report = checker.generate_report(result, format=args.format)
    print(report)

    # Exit with appropriate code
    sys.exit(0 if result["status"] == "pass" else 1)


if __name__ == "__main__":
    main()
