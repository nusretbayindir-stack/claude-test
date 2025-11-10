"""
Agent System with Guardrails & Quality Checks

This package provides a comprehensive agent framework with built-in quality
assurance, guardrails, and validation systems.
"""

__version__ = "1.0.0"
__author__ = "Claude Agent System"

from agents.guardrails.enforcement import GuardrailEnforcement, apply_all_guardrails
from agents.validators.validation_agent import ValidationAgent, trigger_validation

__all__ = [
    "GuardrailEnforcement",
    "apply_all_guardrails",
    "ValidationAgent",
    "trigger_validation",
]
