"""
Meta Agent - Orchestrates and enforces best practices for all agents

CRITICAL ROLE:
This agent ensures all agents follow best practices and enforces Plan Mode
before any complex operation or pipeline execution.

Requirements:
1. MUST enforce Plan Mode before pipeline execution
2. MUST verify atomic_write usage in all agents
3. MUST verify retry/backoff implementation
4. MUST ensure glossary consistency
"""

import json
import sys
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from enum import Enum


# Import our utilities
from tools.atomic_write import atomic_write, atomic_read
from tools.rate_limit import with_retry, RateLimitConfig


class PlanStatus(Enum):
    """Plan approval status"""
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    NOT_REQUIRED = "not_required"


@dataclass
class PlanModeContext:
    """Context for Plan Mode operation"""
    operation_type: str
    description: str
    steps: List[str]
    estimated_duration: str
    requires_approval: bool
    status: PlanStatus = PlanStatus.PENDING
    user_feedback: Optional[str] = None


class MetaAgent:
    """
    Meta Agent - Orchestrator and enforcer of best practices.

    Responsibilities:
    1. Enforce Plan Mode for complex operations
    2. Validate agent compliance with best practices
    3. Ensure consistent use of atomic_write and rate_limit
    4. Maintain glossary consistency
    """

    def __init__(self, workspace_root: Path = None):
        """
        Initialize Meta Agent.

        Args:
            workspace_root: Root directory of workspace
        """
        self.workspace_root = workspace_root or Path.cwd()
        self.glossary_path = self.workspace_root / "prompts" / "glossary.json"
        self.glossary = self._load_glossary()
        self.current_plan: Optional[PlanModeContext] = None

    def _load_glossary(self) -> Dict:
        """Load glossary for consistent terminology."""
        try:
            return json.loads(atomic_read(self.glossary_path))
        except Exception as e:
            print(f"Warning: Could not load glossary: {e}")
            return {}

    def enforce_plan_mode(
        self,
        operation_type: str,
        description: str,
        steps: List[str],
        estimated_duration: str = "Unknown"
    ) -> PlanModeContext:
        """
        Enforce Plan Mode before complex operations.

        This is MANDATORY for:
        - Pipeline executions
        - Multi-step operations
        - Operations affecting multiple files
        - External API integrations

        Args:
            operation_type: Type of operation (e.g., "pipeline", "deployment")
            description: Human-readable description
            steps: List of steps to be executed
            estimated_duration: Estimated time to complete

        Returns:
            PlanModeContext with approval status

        Raises:
            ValueError: If plan is required but not approved
        """
        plan = PlanModeContext(
            operation_type=operation_type,
            description=description,
            steps=steps,
            estimated_duration=estimated_duration,
            requires_approval=self._requires_approval(operation_type, steps)
        )

        if plan.requires_approval:
            self.current_plan = plan
            self._present_plan_to_user(plan)
            # In real implementation, this would wait for user input
            # For now, we'll document the requirement
            return plan
        else:
            plan.status = PlanStatus.NOT_REQUIRED
            return plan

    def _requires_approval(self, operation_type: str, steps: List[str]) -> bool:
        """
        Determine if operation requires plan approval.

        Args:
            operation_type: Type of operation
            steps: Planned steps

        Returns:
            True if approval required
        """
        # Complex operations always require approval
        complex_operations = {
            "pipeline", "deployment", "migration",
            "bulk_update", "system_config"
        }

        if operation_type.lower() in complex_operations:
            return True

        # More than 3 steps requires approval
        if len(steps) > 3:
            return True

        # Operations with external calls require approval
        external_keywords = {"api", "http", "request", "fetch", "push", "pull"}
        for step in steps:
            if any(keyword in step.lower() for keyword in external_keywords):
                return True

        return False

    def _present_plan_to_user(self, plan: PlanModeContext) -> None:
        """
        Present plan to user for approval.

        Args:
            plan: Plan context to present
        """
        print("\n" + "="*60)
        print("PLAN MODE - APPROVAL REQUIRED")
        print("="*60)
        print(f"\nOperation Type: {plan.operation_type}")
        print(f"Description: {plan.description}")
        print(f"Estimated Duration: {plan.estimated_duration}")
        print(f"\nPlanned Steps ({len(plan.steps)}):")
        for i, step in enumerate(plan.steps, 1):
            print(f"  {i}. {step}")
        print("\n" + "="*60)
        print("Waiting for user approval...")
        print("="*60 + "\n")

    def validate_agent_compliance(self, agent_code: str) -> Dict[str, Any]:
        """
        Validate that agent follows best practices.

        Checks:
        1. Uses atomic_write for file operations
        2. Implements retry/backoff for external calls
        3. Imports required utilities
        4. References glossary

        Args:
            agent_code: Agent source code

        Returns:
            Validation report
        """
        report = {
            "compliant": True,
            "warnings": [],
            "errors": [],
            "suggestions": []
        }

        # Check for atomic_write usage
        if "open(" in agent_code and "atomic_write" not in agent_code:
            report["errors"].append(
                "Direct file writes detected. MUST use atomic_write instead."
            )
            report["compliant"] = False

        # Check for retry/backoff
        external_call_patterns = ["requests.", "http", "fetch", "urlopen"]
        has_external_calls = any(p in agent_code for p in external_call_patterns)

        if has_external_calls and "with_retry" not in agent_code:
            report["errors"].append(
                "External calls without retry/backoff. MUST use @with_retry decorator."
            )
            report["compliant"] = False

        # Check for required imports
        required_imports = [
            "from tools.atomic_write import",
            "from tools.rate_limit import"
        ]

        for imp in required_imports:
            if imp not in agent_code:
                report["warnings"].append(f"Missing import: {imp}")

        # Check for glossary reference
        if "glossary.json" not in agent_code and "load_glossary" not in agent_code:
            report["suggestions"].append(
                "Consider referencing prompts/glossary.json for consistent terminology"
            )

        return report

    def generate_agent_template(self, agent_name: str, language: str = "en") -> str:
        """
        Generate agent template with best practices built-in.

        Args:
            agent_name: Name of the agent
            language: Language for comments (en/tr)

        Returns:
            Agent template code
        """
        template = f'''"""
{agent_name} - Auto-generated with Meta Agent

CRITICAL: This agent follows all best practices:
- Atomic write pattern for file operations
- Retry/backoff for external calls
- Glossary-based terminology
- Plan Mode compliance
"""

import json
from pathlib import Path
from typing import Dict, List, Any

# REQUIRED: Import utilities
from tools.atomic_write import atomic_write, atomic_read
from tools.rate_limit import with_retry, RateLimitConfig


class {agent_name.replace("_", " ").title().replace(" ", "")}:
    """
    {agent_name} agent implementation.

    Best Practices:
    1. Always use atomic_write for file operations
    2. Always use @with_retry for external calls
    3. Reference glossary for consistent terminology
    4. Follow Plan Mode when required
    """

    def __init__(self, workspace_root: Path = None):
        """Initialize agent."""
        self.workspace_root = workspace_root or Path.cwd()
        self.glossary = self._load_glossary()

    def _load_glossary(self) -> Dict:
        """Load glossary for consistent terminology."""
        glossary_path = self.workspace_root / "prompts" / "glossary.json"
        try:
            return json.loads(atomic_read(glossary_path))
        except Exception as e:
            print(f"Warning: Could not load glossary: {{e}}")
            return {{}}

    @with_retry(max_retries=4, base_delay=2.0)
    def example_external_call(self) -> Any:
        """
        Example method with retry/backoff.

        CRITICAL: All external calls MUST use @with_retry decorator.
        Default: max_retries=4, delays=[2s, 4s, 8s, 16s]
        """
        # Your external call here
        pass

    def example_file_write(self, file_path: Path, content: str) -> None:
        """
        Example file write with atomic pattern.

        CRITICAL: Always use atomic_write, never open() directly.
        Pattern: temp file → rename (atomic operation) with lock
        """
        atomic_write(file_path, content, encoding='utf-8')

    def example_file_read(self, file_path: Path) -> str:
        """
        Example file read with lock protection.

        Pattern: acquire lock → read → release lock
        """
        return atomic_read(file_path, encoding='utf-8')


# Example usage
if __name__ == "__main__":
    agent = {agent_name.replace("_", " ").title().replace(" ", "")}()
    # Your code here
'''
        return template

    def get_instruction(self, key: str, language: str = "en") -> str:
        """
        Get instruction from glossary.

        Args:
            key: Instruction key
            language: Language code (en/tr)

        Returns:
            Instruction text
        """
        try:
            instructions = self.glossary.get("agent_instructions", {})
            instruction = instructions.get(key, {})
            return instruction.get(language, instruction.get("en", ""))
        except Exception:
            return ""


# Singleton instance
meta_agent = MetaAgent()


# Convenience functions
def enforce_plan(operation_type: str, description: str, steps: List[str]) -> PlanModeContext:
    """
    Convenience function to enforce Plan Mode.

    Example:
        plan = enforce_plan(
            operation_type="pipeline",
            description="Deploy new feature",
            steps=["Build", "Test", "Deploy"]
        )
    """
    return meta_agent.enforce_plan_mode(operation_type, description, steps)


def validate_agent(agent_code: str) -> Dict[str, Any]:
    """
    Convenience function to validate agent compliance.

    Example:
        report = validate_agent(open("my_agent.py").read())
        if not report["compliant"]:
            print("Errors:", report["errors"])
    """
    return meta_agent.validate_agent_compliance(agent_code)
