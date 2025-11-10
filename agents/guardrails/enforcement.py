"""
Guardrails Enforcement System

Implements the core guardrail frameworks:
- PSL (Problem-Solution-Learn)
- Outcome-first thinking
- Scarcity mindset
- Risk Reversal
- Honesty Protocol
"""

from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass
from enum import Enum
import json


class GuardrailType(Enum):
    """Types of guardrails"""
    PSL = "psl"
    OUTCOME_FIRST = "outcome_first"
    SCARCITY = "scarcity"
    RISK_REVERSAL = "risk_reversal"
    HONESTY = "honesty"
    ROCKET9 = "rocket9"
    ASK3 = "ask3"
    BAMF = "bamf"


@dataclass
class PSLResult:
    """Result of PSL analysis"""
    problem: str
    solution: str
    learn: str
    applied: bool = True


@dataclass
class OutcomeDefinition:
    """Outcome-first definition"""
    desired_outcome: str
    success_criteria: List[str]
    done_looks_like: str


@dataclass
class RiskAssessment:
    """Risk reversal assessment"""
    potential_risks: List[str]
    mitigation_strategies: Dict[str, str]
    fallback_plan: Optional[str] = None


class GuardrailEnforcement:
    """
    Main guardrail enforcement system.
    Applies all quality frameworks before agent execution.
    """

    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {}
        self.enabled_guardrails = self.config.get('enabled_guardrails', [
            GuardrailType.PSL,
            GuardrailType.OUTCOME_FIRST,
            GuardrailType.SCARCITY,
            GuardrailType.RISK_REVERSAL,
            GuardrailType.HONESTY
        ])

    def apply_psl(self, task_description: str, context: Optional[Dict] = None) -> PSLResult:
        """
        Apply PSL (Problem-Solution-Learn) framework.

        Forces structured thinking before execution.
        """
        psl = PSLResult(
            problem="",
            solution="",
            learn=""
        )

        # Extract problem
        psl.problem = self._extract_problem(task_description, context)

        # Formulate solution approach
        psl.solution = self._formulate_solution(psl.problem, context)

        # Identify learning opportunity
        psl.learn = self._identify_learning(task_description, context)

        return psl

    def apply_outcome_first(self, task_description: str,
                           context: Optional[Dict] = None) -> OutcomeDefinition:
        """
        Apply Outcome-First thinking.

        Defines clear success criteria before starting.
        """
        outcome = OutcomeDefinition(
            desired_outcome="",
            success_criteria=[],
            done_looks_like=""
        )

        # Define desired outcome
        outcome.desired_outcome = self._define_outcome(task_description, context)

        # Set success criteria
        outcome.success_criteria = self._set_success_criteria(task_description, context)

        # Describe what "done" looks like
        outcome.done_looks_like = self._describe_done_state(task_description, context)

        return outcome

    def apply_scarcity(self, task_description: str,
                      context: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Apply Scarcity mindset.

        Ensures efficient resource usage.
        """
        return {
            "efficiency_checks": [
                "Minimize token usage",
                "Avoid redundant processing",
                "Use optimal tools",
                "Don't over-engineer",
                "Ask clarifying questions early"
            ],
            "resource_optimization": True,
            "quick_validation": self._should_ask_clarifying_questions(task_description)
        }

    def apply_risk_reversal(self, task_description: str,
                           context: Optional[Dict] = None) -> RiskAssessment:
        """
        Apply Risk Reversal.

        Identifies and mitigates risks before execution.
        """
        risks = self._identify_risks(task_description, context)
        mitigations = self._create_mitigations(risks)
        fallback = self._create_fallback_plan(task_description, context)

        return RiskAssessment(
            potential_risks=risks,
            mitigation_strategies=mitigations,
            fallback_plan=fallback
        )

    def apply_honesty_protocol(self, knowledge_check: str,
                               confidence_level: float) -> Dict[str, Any]:
        """
        Apply Honesty Protocol.

        Ensures honest communication about uncertainty.
        """
        if confidence_level >= 0.9:
            certainty = "✓ Known with certainty"
        elif confidence_level >= 0.7:
            certainty = "~ Reasonably confident"
        elif confidence_level >= 0.5:
            certainty = "? Uncertain"
        else:
            certainty = "✗ Don't know"

        return {
            "certainty_level": certainty,
            "confidence_score": confidence_level,
            "should_admit_uncertainty": confidence_level < 0.7,
            "recommendation": "State honestly if uncertain" if confidence_level < 0.7 else "Proceed"
        }

    def apply_rocket9(self, output: Any, context: Optional[Dict] = None) -> Dict[str, bool]:
        """
        Apply Rocket 9 checklist.

        Returns checklist results.
        """
        return {
            "clarity": self._check_rocket9_clarity(output),
            "completeness": self._check_rocket9_completeness(output, context),
            "correctness": self._check_rocket9_correctness(output),
            "consistency": self._check_rocket9_consistency(output),
            "conciseness": self._check_rocket9_conciseness(output),
            "context": self._check_rocket9_context(output, context),
            "compliance": self._check_rocket9_compliance(output, context),
            "creativity": self._check_rocket9_creativity(output),
            "confirmation": self._check_rocket9_confirmation(output)
        }

    def apply_ask3(self, proposed_response: str,
                   original_question: str) -> Dict[str, Any]:
        """
        Apply Ask×3 protocol.

        Triple-check before finalizing.
        """
        return {
            "ask1_truly_answers": self._does_it_answer(proposed_response, original_question),
            "ask2_assumptions": self._what_assumptions(proposed_response),
            "ask3_improvements": self._what_could_improve(proposed_response)
        }

    def apply_bamf(self, context: Optional[Dict] = None) -> Dict[str, List[str]]:
        """
        Apply BAMF (Be A Master Facilitator) principles.

        Returns facilitation checklist.
        """
        return {
            "be_proactive": [
                "Identify potential issues early",
                "Anticipate edge cases",
                "Think ahead"
            ],
            "anticipate_needs": [
                "What will user need next?",
                "What questions might arise?",
                "What dependencies exist?"
            ],
            "make_simple": [
                "Break down complexity",
                "Use clear language",
                "Provide examples"
            ],
            "facilitate_smooth": [
                "Remove friction points",
                "Streamline workflows",
                "Provide clear next steps"
            ]
        }

    # Helper methods for PSL
    def _extract_problem(self, task: str, context: Optional[Dict]) -> str:
        """Extract the core problem from task description"""
        # In a real implementation, this would use NLP/analysis
        return f"Problem identified: {task[:100]}"

    def _formulate_solution(self, problem: str, context: Optional[Dict]) -> str:
        """Formulate solution approach"""
        return "Solution approach formulated based on problem analysis"

    def _identify_learning(self, task: str, context: Optional[Dict]) -> str:
        """Identify learning opportunities"""
        return "Learning opportunity identified for future improvement"

    # Helper methods for Outcome-First
    def _define_outcome(self, task: str, context: Optional[Dict]) -> str:
        """Define desired outcome"""
        return f"Desired outcome from: {task[:100]}"

    def _set_success_criteria(self, task: str, context: Optional[Dict]) -> List[str]:
        """Set success criteria"""
        return [
            "Task completed as specified",
            "Quality standards met",
            "No errors or issues"
        ]

    def _describe_done_state(self, task: str, context: Optional[Dict]) -> str:
        """Describe what 'done' looks like"""
        return "Task is complete when all success criteria are met"

    # Helper methods for Scarcity
    def _should_ask_clarifying_questions(self, task: str) -> bool:
        """Determine if clarifying questions needed"""
        ambiguous_keywords = ['maybe', 'could', 'might', 'possibly', 'unclear']
        return any(keyword in task.lower() for keyword in ambiguous_keywords)

    # Helper methods for Risk Reversal
    def _identify_risks(self, task: str, context: Optional[Dict]) -> List[str]:
        """Identify potential risks"""
        risks = []

        # Check for common risk patterns
        if 'delete' in task.lower() or 'remove' in task.lower():
            risks.append("Data loss risk")

        if 'production' in task.lower() or 'deploy' in task.lower():
            risks.append("Production impact risk")

        if 'financial' in task.lower() or 'payment' in task.lower():
            risks.append("Financial accuracy risk")

        if not risks:
            risks.append("Standard execution risk")

        return risks

    def _create_mitigations(self, risks: List[str]) -> Dict[str, str]:
        """Create mitigation strategies for risks"""
        mitigations = {}
        for risk in risks:
            if "data loss" in risk.lower():
                mitigations[risk] = "Create backup before deletion"
            elif "production" in risk.lower():
                mitigations[risk] = "Test in staging first"
            elif "financial" in risk.lower():
                mitigations[risk] = "Double-check all calculations"
            else:
                mitigations[risk] = "Implement error handling and validation"

        return mitigations

    def _create_fallback_plan(self, task: str, context: Optional[Dict]) -> str:
        """Create fallback plan"""
        return "If primary approach fails, notify user and request alternative approach"

    # Helper methods for Rocket 9
    def _check_rocket9_clarity(self, output: Any) -> bool:
        return True  # Implement actual check

    def _check_rocket9_completeness(self, output: Any, context: Optional[Dict]) -> bool:
        return True  # Implement actual check

    def _check_rocket9_correctness(self, output: Any) -> bool:
        return True  # Implement actual check

    def _check_rocket9_consistency(self, output: Any) -> bool:
        return True  # Implement actual check

    def _check_rocket9_conciseness(self, output: Any) -> bool:
        return True  # Implement actual check

    def _check_rocket9_context(self, output: Any, context: Optional[Dict]) -> bool:
        return True  # Implement actual check

    def _check_rocket9_compliance(self, output: Any, context: Optional[Dict]) -> bool:
        return True  # Implement actual check

    def _check_rocket9_creativity(self, output: Any) -> bool:
        return True  # Implement actual check

    def _check_rocket9_confirmation(self, output: Any) -> bool:
        return True  # Implement actual check

    # Helper methods for Ask×3
    def _does_it_answer(self, response: str, question: str) -> bool:
        return True  # Implement actual check

    def _what_assumptions(self, response: str) -> List[str]:
        return []  # Implement actual analysis

    def _what_could_improve(self, response: str) -> List[str]:
        return []  # Implement actual analysis


def apply_all_guardrails(task: str, context: Optional[Dict] = None) -> Dict[str, Any]:
    """
    Convenience function to apply all guardrails at once.

    Returns comprehensive guardrail analysis.
    """
    enforcement = GuardrailEnforcement()

    return {
        "psl": enforcement.apply_psl(task, context),
        "outcome_first": enforcement.apply_outcome_first(task, context),
        "scarcity": enforcement.apply_scarcity(task, context),
        "risk_reversal": enforcement.apply_risk_reversal(task, context),
        "bamf": enforcement.apply_bamf(context)
    }


# Example usage
if __name__ == "__main__":
    task = "Generate a CSV file with customer data and send it to the client"

    guardrails = apply_all_guardrails(task)
    print(json.dumps(guardrails, indent=2, default=str))
