#!/usr/bin/env python3
"""
Base Agent - Abstract base class for all specialized agents
"""

from abc import ABC, abstractmethod
from typing import Dict, Any
import json
from pathlib import Path


class BaseAgent(ABC):
    """
    Abstract base class for all specialized agents.
    Each agent must implement the execute method.
    """

    def __init__(self, context: Dict[str, Any]):
        """
        Initialize the agent with context.

        Args:
            context: Pipeline context from meta orchestrator
        """
        self.context = context
        self.pipeline_id = context.get('pipeline_id')
        self.language = context.get('language', 'en')
        self.location = context.get('location', {})
        self.industry = context.get('industry')
        self.user_inputs = context.get('user_inputs', {})
        self.guardrails = context.get('guardrails', {})

    @abstractmethod
    def execute(self) -> Dict[str, Any]:
        """
        Execute the agent's main logic.

        Returns:
            Dictionary with execution results
        """
        pass

    def load_context(self, context_path: str) -> Dict[str, Any]:
        """
        Load context from JSON file.

        Args:
            context_path: Path to context JSON file

        Returns:
            Context dictionary
        """
        with open(context_path, 'r', encoding='utf-8') as f:
            return json.load(f)

    def save_result(self, result: Dict[str, Any], output_dir: str = "./output") -> str:
        """
        Save agent execution result.

        Args:
            result: Result dictionary
            output_dir: Output directory path

        Returns:
            Path to saved result file
        """
        output_path = Path(output_dir) / self.pipeline_id
        output_path.mkdir(parents=True, exist_ok=True)

        result_file = output_path / f"{self.__class__.__name__.lower()}_result.json"

        with open(result_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, ensure_ascii=False)

        return str(result_file)

    def log(self, message: str, level: str = "INFO"):
        """
        Log a message.

        Args:
            message: Log message
            level: Log level (INFO, WARNING, ERROR)
        """
        print(f"[{level}] [{self.__class__.__name__}] {message}")
