#!/usr/bin/env python3
"""
Example Agent Implementation with Guardrails

Demonstrates how to create an agent that uses all quality frameworks.
"""

import sys
from pathlib import Path
from typing import Dict, Any, Optional

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from agents.validators.validation_agent import trigger_validation, OutputType
from agents.guardrails.enforcement import GuardrailEnforcement


class ExampleAgent:
    """
    Example agent that demonstrates proper use of guardrails and quality checks.

    This agent generates CSV lists with full quality assurance.
    """

    def __init__(self, name: str = "Example Agent"):
        self.name = name
        self.guardrails = GuardrailEnforcement()
        self.system_prompt = self._load_system_prompt()

    def _load_system_prompt(self) -> str:
        """Load system prompt with all frameworks"""
        prompt_file = Path(__file__).parent.parent / "prompts" / "system_prompt_template.md"

        if prompt_file.exists():
            template = prompt_file.read_text()
            return template.replace("{AGENT_PURPOSE}", "generate high-quality CSV data exports") \
                          .replace("{OUTCOME_DESCRIPTION}", "accurate, well-formatted CSV files")

        return "You are a quality-focused agent."

    def process_task(self, task: str, context: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Process a task with full guardrail enforcement.

        This method demonstrates the complete workflow:
        1. Apply PSL framework
        2. Define outcome-first
        3. Consider scarcity
        4. Apply risk reversal
        5. Execute task
        6. Validate output
        7. Apply Rocket 9
        8. Apply Ask×3
        9. Deliver or reject

        Args:
            task: Task description
            context: Additional context

        Returns:
            Task result with quality report
        """
        context = context or {}
        result = {
            "task": task,
            "status": "processing",
            "output": None,
            "quality_report": {},
            "guardrails_applied": []
        }

        # Step 1: Apply PSL (Problem-Solution-Learn)
        print(f"\n[{self.name}] Applying PSL framework...")
        psl = self.guardrails.apply_psl(task, context)
        result["guardrails_applied"].append("PSL")

        print(f"  Problem: {psl.problem}")
        print(f"  Solution: {psl.solution}")
        print(f"  Learn: {psl.learn}")

        # Step 2: Apply Outcome-First thinking
        print(f"\n[{self.name}] Defining outcome...")
        outcome = self.guardrails.apply_outcome_first(task, context)
        result["guardrails_applied"].append("Outcome-First")

        print(f"  Desired Outcome: {outcome.desired_outcome}")
        print(f"  Success Criteria: {', '.join(outcome.success_criteria)}")

        # Step 3: Apply Scarcity mindset
        print(f"\n[{self.name}] Checking efficiency...")
        scarcity = self.guardrails.apply_scarcity(task, context)
        result["guardrails_applied"].append("Scarcity")

        if scarcity.get("quick_validation"):
            print("  ⚠ Consider asking clarifying questions before proceeding")
            # In real implementation, might pause for user input

        # Step 4: Apply Risk Reversal
        print(f"\n[{self.name}] Assessing risks...")
        risks = self.guardrails.apply_risk_reversal(task, context)
        result["guardrails_applied"].append("Risk Reversal")

        print(f"  Identified Risks: {', '.join(risks.potential_risks)}")
        for risk, mitigation in risks.mitigation_strategies.items():
            print(f"    - {risk}: {mitigation}")

        # Step 5: Execute task (example: generate CSV)
        print(f"\n[{self.name}] Executing task...")
        try:
            output = self._execute_task(task, context)
            result["output"] = output
            result["status"] = "executed"
        except Exception as e:
            result["status"] = "failed"
            result["error"] = str(e)
            return result

        # Step 6: Validate output with Validation Agent
        print(f"\n[{self.name}] Triggering Validation Agent...")
        validation_result = trigger_validation(
            output,
            "csv_list",
            context
        )
        result["quality_report"]["validation"] = validation_result

        if not validation_result["passed"]:
            print("  ✗ Validation FAILED")
            for issue in validation_result.get("issues", []):
                print(f"    - {issue.get('severity', '?').upper()}: {issue.get('message', 'N/A')}")

            result["status"] = "validation_failed"
            return result
        else:
            print(f"  ✓ Validation PASSED (Score: {validation_result.get('score', 0):.1f}/100)")

        # Step 7: Apply Rocket 9
        print(f"\n[{self.name}] Applying Rocket 9 checklist...")
        rocket9 = self.guardrails.apply_rocket9(output, context)
        result["quality_report"]["rocket9"] = rocket9
        result["guardrails_applied"].append("Rocket 9")

        for check, passed in rocket9.items():
            status = "✓" if passed else "✗"
            print(f"  {status} {check.title()}")

        # Step 8: Apply Ask×3
        print(f"\n[{self.name}] Applying Ask×3 protocol...")
        ask3 = self.guardrails.apply_ask3(str(output), task)
        result["quality_report"]["ask3"] = ask3
        result["guardrails_applied"].append("Ask×3")

        # Step 9: Final decision
        all_passed = (
            validation_result["passed"] and
            all(rocket9.values())
        )

        if all_passed:
            result["status"] = "completed"
            print(f"\n[{self.name}] ✓ Task completed successfully with all quality checks passed")
        else:
            result["status"] = "completed_with_warnings"
            print(f"\n[{self.name}] ⚠ Task completed but some quality checks have warnings")

        return result

    def _execute_task(self, task: str, context: Dict) -> str:
        """
        Execute the actual task.

        This is a simple example that generates a CSV.
        In a real implementation, this would use an LLM or other logic.
        """
        # Example: Generate a simple CSV
        csv_output = """Name,Email,Status
John Doe,john@example.com,Active
Jane Smith,jane@example.com,Active
Bob Johnson,bob@example.com,Inactive"""

        return csv_output

    def demonstrate_honesty_protocol(self, question: str, confidence: float) -> str:
        """
        Demonstrate honesty protocol in action.

        Args:
            question: A question that might be uncertain
            confidence: Confidence level (0.0 to 1.0)

        Returns:
            Response following honesty protocol
        """
        honesty_check = self.guardrails.apply_honesty_protocol(question, confidence)

        if honesty_check["should_admit_uncertainty"]:
            return f"I'm not certain about this. {honesty_check['certainty_level']}\n" \
                   f"Confidence: {confidence:.0%}\n" \
                   f"Recommendation: {honesty_check['recommendation']}"
        else:
            return f"Based on my knowledge ({honesty_check['certainty_level']}), here is the answer..."


def main():
    """
    Demonstrate the example agent in action.
    """
    print("=" * 70)
    print("EXAMPLE AGENT WITH GUARDRAILS & QUALITY CHECKS")
    print("=" * 70)

    # Create agent
    agent = ExampleAgent("CSV Generator Agent")

    # Example task
    task = "Generate a CSV file with user data including name, email, and status"

    # Process with full quality assurance
    result = agent.process_task(task, context={
        "required_fields": ["Name", "Email", "Status"]
    })

    # Display result
    print("\n" + "=" * 70)
    print("FINAL RESULT")
    print("=" * 70)
    print(f"Status: {result['status']}")
    print(f"Guardrails Applied: {', '.join(result['guardrails_applied'])}")

    if result.get("output"):
        print(f"\nOutput:\n{result['output']}")

    # Demonstrate honesty protocol
    print("\n" + "=" * 70)
    print("HONESTY PROTOCOL DEMONSTRATION")
    print("=" * 70)

    print("\nScenario 1: High confidence (0.95)")
    print(agent.demonstrate_honesty_protocol(
        "What is the capital of France?",
        0.95
    ))

    print("\nScenario 2: Low confidence (0.40)")
    print(agent.demonstrate_honesty_protocol(
        "What will the stock market do tomorrow?",
        0.40
    ))


if __name__ == "__main__":
    main()
