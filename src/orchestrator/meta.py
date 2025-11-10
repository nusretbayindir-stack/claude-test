#!/usr/bin/env python3
"""
Meta Orchestrator - Routes tasks to specialized agents
Guardrails: PSL, 5-Day Sprint, Rocket 9, Ask×3, BAMF
Multilingual & Multi-city support
"""

import json
import os
import uuid
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional


class MetaOrchestrator:
    """
    Orchestrates routing to specialized agents based on task type.
    Manages context persistence and multilingual interactions.
    """

    AGENT_ROUTING = {
        'research': 'research',
        'outreach': 'outreach',
        'booking': 'booking',
        'sales': 'sales',
        'offer': 'offer_engine',
        'onboarding': 'onboarding',
        'monitoring': 'monitoring',
        'retention': 'retention',
        'validation': 'validation',
        'evidence': 'evidence'
    }

    QUESTIONS = {
        'en': {
            'goal': "What is your main goal for this task?",
            'resources': "Which resources do you want to use? (LinkedIn/GMaps/Chamber/etc.)",
            'output_format': "What output format do you prefer? (CSV/MD/PDF)",
            'depth': "How deep should the analysis be? (quick/deep)",
            'language': "What language should I use? (en/tr/etc.)"
        },
        'tr': {
            'goal': "Bu görev için ana hedefiniz nedir?",
            'resources': "Hangi kaynakları kullanmak istersiniz? (LinkedIn/GMaps/Chamber/vb.)",
            'output_format': "Hangi çıktı formatını tercih edersiniz? (CSV/MD/PDF)",
            'depth': "Analiz ne kadar detaylı olmalı? (quick/deep)",
            'language': "Hangi dili kullanmamı istersiniz? (en/tr/vb.)"
        }
    }

    def __init__(self, base_dir: str = "./state/context"):
        """Initialize the meta orchestrator."""
        self.base_dir = Path(base_dir)
        self.base_dir.mkdir(parents=True, exist_ok=True)
        self.pipeline_id = str(uuid.uuid4())
        self.context_dir = self.base_dir / self.pipeline_id
        self.context_dir.mkdir(parents=True, exist_ok=True)

    def ask_user_inputs(self, lang: str = 'en') -> Dict[str, Any]:
        """
        Ask user for required inputs based on language.

        Args:
            lang: Language code (en, tr, etc.)

        Returns:
            Dictionary of user inputs
        """
        questions = self.QUESTIONS.get(lang, self.QUESTIONS['en'])

        print(f"\n{'='*60}")
        print(f"Meta Orchestrator - {'Multi-city & Multilingual' if lang == 'en' else 'Çok şehirli ve Çok dilli'}")
        print(f"{'='*60}\n")

        inputs = {}

        # In a real CLI application, we'd use input() here
        # For this implementation, we'll return a template
        return {
            'goal': '',
            'resources': [],
            'output_format': 'CSV',
            'depth': 'quick',
            'language': lang,
            'timestamp': datetime.utcnow().isoformat(),
            'pipeline_id': self.pipeline_id
        }

    def create_plan_context(
        self,
        task: str,
        city: str,
        country: str,
        industry: str,
        lang: str,
        user_inputs: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Create plan.context.json from user inputs and task parameters.

        Args:
            task: Task type (research, outreach, etc.)
            city: Target city
            country: Target country
            industry: Target industry
            lang: Language code
            user_inputs: Dictionary of user inputs

        Returns:
            Plan context dictionary
        """
        return {
            'pipeline_id': self.pipeline_id,
            'task': task,
            'location': {
                'city': city,
                'country': country
            },
            'industry': industry,
            'language': lang,
            'user_inputs': user_inputs,
            'metadata': {
                'created_at': datetime.utcnow().isoformat(),
                'version': '1.0.0',
                'orchestrator': 'meta'
            },
            'guardrails': {
                'psl': True,
                'sprint_days': 5,
                'rocket_9': True,
                'ask_x3': True,
                'bamf': True
            }
        }

    def merge_context(self, new_context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Atomically merge new context with existing latest.context.json.

        Args:
            new_context: New context to merge

        Returns:
            Merged context dictionary
        """
        latest_path = self.context_dir / "latest.context.json"

        # Load existing context if it exists
        existing_context = {}
        if latest_path.exists():
            with open(latest_path, 'r', encoding='utf-8') as f:
                existing_context = json.load(f)

        # Deep merge strategy: new values override old ones
        merged = {**existing_context, **new_context}

        # Save merged context atomically using temp file + rename
        temp_path = latest_path.with_suffix('.tmp')
        with open(temp_path, 'w', encoding='utf-8') as f:
            json.dump(merged, f, indent=2, ensure_ascii=False)

        # Atomic rename
        temp_path.replace(latest_path)

        # Also save timestamped version
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        history_path = self.context_dir / f"{timestamp}.context.json"
        with open(history_path, 'w', encoding='utf-8') as f:
            json.dump(merged, f, indent=2, ensure_ascii=False)

        return merged

    def route_to_agent(self, task: str) -> str:
        """
        Route task to appropriate agent.

        Args:
            task: Task type

        Returns:
            Agent name

        Raises:
            ValueError: If task type is unknown
        """
        agent = self.AGENT_ROUTING.get(task.lower())
        if not agent:
            raise ValueError(
                f"Unknown task type: {task}. "
                f"Valid tasks: {', '.join(self.AGENT_ROUTING.keys())}"
            )
        return agent

    def orchestrate(
        self,
        task: str,
        city: str,
        country: str,
        industry: str,
        lang: str = 'en'
    ) -> Dict[str, Any]:
        """
        Main orchestration flow.

        Args:
            task: Task type (research, outreach, etc.)
            city: Target city
            country: Target country
            industry: Target industry
            lang: Language code

        Returns:
            Dictionary with routing information and context
        """
        # Step 1: Ask user for inputs
        user_inputs = self.ask_user_inputs(lang)

        # Step 2: Create plan context
        plan_context = self.create_plan_context(
            task, city, country, industry, lang, user_inputs
        )

        # Step 3: Merge with existing context
        merged_context = self.merge_context(plan_context)

        # Step 4: Route to appropriate agent
        target_agent = self.route_to_agent(task)

        return {
            'pipeline_id': self.pipeline_id,
            'target_agent': target_agent,
            'context': merged_context,
            'context_path': str(self.context_dir / "latest.context.json")
        }


def main():
    """Example usage of the meta orchestrator."""
    orchestrator = MetaOrchestrator()

    # Example: Route a research task
    result = orchestrator.orchestrate(
        task='research',
        city='Istanbul',
        country='Turkey',
        industry='Technology',
        lang='tr'
    )

    print(f"\nPipeline ID: {result['pipeline_id']}")
    print(f"Target Agent: {result['target_agent']}")
    print(f"Context saved to: {result['context_path']}")
    print(f"\nContext preview:")
    print(json.dumps(result['context'], indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
