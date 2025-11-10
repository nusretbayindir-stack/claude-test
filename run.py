#!/usr/bin/env python3
"""
Meta Orchestrator CLI Runner
Simple command-line interface for the orchestrator system
"""

import sys
import json
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.orchestrator import MetaOrchestrator
from src.agents import (
    ResearchAgent, OutreachAgent, BookingAgent, SalesAgent,
    OfferEngine, OnboardingAgent, MonitoringAgent,
    RetentionAgent, ValidationAgent, EvidenceAgent
)


AGENT_MAP = {
    'research': ResearchAgent,
    'outreach': OutreachAgent,
    'booking': BookingAgent,
    'sales': SalesAgent,
    'offer_engine': OfferEngine,
    'onboarding': OnboardingAgent,
    'monitoring': MonitoringAgent,
    'retention': RetentionAgent,
    'validation': ValidationAgent,
    'evidence': EvidenceAgent
}


def print_banner():
    """Print welcome banner."""
    print("\n" + "="*70)
    print("  META ORCHESTRATOR - Multilingual & Multi-city Platform")
    print("  Çok dilli ve çok şehirli iş zekası platformu")
    print("="*70 + "\n")


def get_user_input(prompt: str, default: str = "") -> str:
    """Get user input with optional default."""
    if default:
        response = input(f"{prompt} [{default}]: ").strip()
        return response if response else default
    return input(f"{prompt}: ").strip()


def main():
    """Main CLI entry point."""
    print_banner()

    # Get task parameters
    print("Enter task parameters:\n")

    task = get_user_input("Task type (research/outreach/booking/sales/offer/onboarding/monitoring/retention/validation/evidence)", "research")
    city = get_user_input("City", "Istanbul")
    country = get_user_input("Country", "Turkey")
    industry = get_user_input("Industry", "Technology")
    lang = get_user_input("Language (en/tr)", "en")

    print(f"\n{'='*70}")
    print("INITIALIZING ORCHESTRATOR...")
    print(f"{'='*70}\n")

    # Initialize orchestrator
    orchestrator = MetaOrchestrator()

    # Orchestrate the task
    result = orchestrator.orchestrate(
        task=task,
        city=city,
        country=country,
        industry=industry,
        lang=lang
    )

    print(f"\n{'='*70}")
    print("ROUTING COMPLETE")
    print(f"{'='*70}\n")
    print(f"Pipeline ID: {result['pipeline_id']}")
    print(f"Target Agent: {result['target_agent']}")
    print(f"Context saved to: {result['context_path']}\n")

    # Ask if user wants to execute the agent
    execute = get_user_input("Execute the agent now? (y/n)", "y")

    if execute.lower() == 'y':
        agent_class = AGENT_MAP.get(result['target_agent'])
        if agent_class:
            print(f"\n{'='*70}")
            print(f"EXECUTING {result['target_agent'].upper()}")
            print(f"{'='*70}\n")

            agent = agent_class(result['context'])
            agent_result = agent.execute()

            # Save result
            output_path = agent.save_result(agent_result)

            print(f"\n{'='*70}")
            print("EXECUTION COMPLETE")
            print(f"{'='*70}\n")
            print(f"Results saved to: {output_path}")
            print(f"\nResult preview:")
            print(json.dumps(agent_result, indent=2, ensure_ascii=False))
        else:
            print(f"\nError: Agent '{result['target_agent']}' not found")

    print(f"\n{'='*70}")
    print("Session complete!")
    print(f"{'='*70}\n")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user.")
        sys.exit(0)
    except Exception as e:
        print(f"\nError: {e}")
        sys.exit(1)
