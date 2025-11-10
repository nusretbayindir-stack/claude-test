# Meta Orchestrator Routing System

A multilingual, multi-city business intelligence and automation platform with intelligent agent routing.

## Overview

The Meta Orchestrator is a sophisticated routing system that directs tasks to specialized agents based on the task type. It supports multiple languages (Turkish, English, etc.) and cities, making it ideal for international business operations.

### Guardrails

- **PSL**: Protocol Security Layer
- **5-Day Sprint**: Agile sprint methodology
- **Rocket 9**: 9-step acceleration framework
- **Ask×3**: Triple confirmation for critical decisions
- **BAMF**: Business Automation & Monitoring Framework

## Architecture

```
meta-orchestrator/
├── src/
│   ├── orchestrator/
│   │   └── meta.py           # Main orchestrator with routing logic
│   ├── agents/
│   │   ├── base_agent.py     # Abstract base class
│   │   ├── research_agent.py
│   │   ├── outreach_agent.py
│   │   ├── booking_agent.py
│   │   ├── sales_agent.py
│   │   ├── offer_engine.py
│   │   ├── onboarding_agent.py
│   │   ├── monitoring_agent.py
│   │   ├── retention_agent.py
│   │   ├── validation_agent.py
│   │   └── evidence_agent.py
│   └── utils/
├── state/
│   └── context/              # Pipeline context storage
├── config/                   # Configuration files
└── output/                   # Agent output files
```

## Features

### Multi-Agent System

The system includes 10 specialized agents:

1. **Research Agent**: Market research, competitor analysis, data gathering
2. **Outreach Agent**: Multi-channel communication campaigns
3. **Booking Agent**: Meeting scheduling and calendar management
4. **Sales Agent**: Sales pipeline and proposal management
5. **Offer Engine**: Custom offer generation and pricing
6. **Onboarding Agent**: Client onboarding workflows
7. **Monitoring Agent**: System and client health monitoring
8. **Retention Agent**: Client engagement and churn prevention
9. **Validation Agent**: Data quality and validation
10. **Evidence Agent**: Documentation and audit trails

### Multilingual Support

- English (en)
- Turkish (tr)
- Extensible to other languages

### Context Management

- Atomic context merging with `plan.context.json`
- Timestamped context history
- Pipeline-specific context storage

## Installation

```bash
# Clone the repository
git clone <repository-url>
cd meta-orchestrator

# Create virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## Usage

### Basic Usage

```python
from src.orchestrator import MetaOrchestrator

# Initialize orchestrator
orchestrator = MetaOrchestrator()

# Execute a task
result = orchestrator.orchestrate(
    task='research',
    city='Istanbul',
    country='Turkey',
    industry='Technology',
    lang='tr'
)

print(f"Routed to: {result['target_agent']}")
print(f"Context saved: {result['context_path']}")
```

### Command Line Interface

```bash
# Run the orchestrator
python src/orchestrator/meta.py
```

### Using Specific Agents

```python
from src.agents import ResearchAgent
import json

# Load context
with open('state/context/{pipeline_id}/latest.context.json', 'r') as f:
    context = json.load(f)

# Execute agent
agent = ResearchAgent(context)
result = agent.execute()
```

## Task Routing

The orchestrator routes tasks based on the `TASK` parameter:

| Task | Routes To | Description |
|------|-----------|-------------|
| research | ResearchAgent | Market and competitor research |
| outreach | OutreachAgent | Communication campaigns |
| booking | BookingAgent | Meeting scheduling |
| sales | SalesAgent | Sales pipeline management |
| offer | OfferEngine | Offer generation |
| onboarding | OnboardingAgent | Client onboarding |
| monitoring | MonitoringAgent | System monitoring |
| retention | RetentionAgent | Client retention |
| validation | ValidationAgent | Data validation |
| evidence | EvidenceAgent | Evidence collection |

## Configuration

### User Inputs

The orchestrator collects the following inputs:

1. **Goal**: Main objective of the task
2. **Resources**: Data sources (LinkedIn, Google Maps, Chamber of Commerce, etc.)
3. **Output Format**: CSV, MD (Markdown), or PDF
4. **Depth**: Analysis depth (quick or deep)
5. **Language**: Preferred language (en, tr, etc.)

### Context Structure

```json
{
  "pipeline_id": "uuid",
  "task": "research",
  "location": {
    "city": "Istanbul",
    "country": "Turkey"
  },
  "industry": "Technology",
  "language": "tr",
  "user_inputs": {
    "goal": "",
    "resources": [],
    "output_format": "CSV",
    "depth": "quick"
  },
  "metadata": {
    "created_at": "2025-11-09T...",
    "version": "1.0.0",
    "orchestrator": "meta"
  },
  "guardrails": {
    "psl": true,
    "sprint_days": 5,
    "rocket_9": true,
    "ask_x3": true,
    "bamf": true
  }
}
```

## Development

### Adding a New Agent

1. Create a new agent class inheriting from `BaseAgent`
2. Implement the `execute()` method
3. Add routing rule in `MetaOrchestrator.AGENT_ROUTING`
4. Register in `src/agents/__init__.py`

Example:

```python
from .base_agent import BaseAgent

class NewAgent(BaseAgent):
    def execute(self):
        self.log("Starting new agent task")
        # Implementation here
        return {
            'status': 'completed',
            'pipeline_id': self.pipeline_id,
            'agent': 'new_agent',
            'results': {}
        }
```

### Adding Language Support

Add translations to `MetaOrchestrator.QUESTIONS`:

```python
QUESTIONS = {
    'fr': {
        'goal': "Quel est votre objectif principal?",
        # ... other questions
    }
}
```

## Output Formats

### CSV
Structured data export for spreadsheet analysis

### Markdown (MD)
Human-readable reports and documentation

### PDF
Professional formatted reports

## Best Practices

1. **Always validate inputs** before processing
2. **Use atomic context updates** to prevent race conditions
3. **Log all agent activities** for audit trails
4. **Implement error handling** in agent execute methods
5. **Follow the 5-Day Sprint** methodology
6. **Apply Ask×3** for critical decisions

## Troubleshooting

### Context Not Merging
- Check file permissions on `state/context/` directory
- Verify JSON format in context files

### Agent Not Found
- Ensure task name matches routing table
- Check agent import in `__init__.py`

### Language Not Supported
- Add language to `QUESTIONS` dictionary
- Update agent implementations for multilingual support

## Contributing

1. Fork the repository
2. Create a feature branch
3. Implement changes with tests
4. Submit pull request

## License

[Specify License]

## Contact

For questions and support, please open an issue in the repository.

## Roadmap

- [ ] Add API endpoint support
- [ ] Implement real data source integrations
- [ ] Add dashboard for monitoring
- [ ] Expand language support
- [ ] Add unit tests and integration tests
- [ ] Implement agent orchestration workflows
- [ ] Add webhook support for external integrations

---

**Version**: 1.0.0
**Last Updated**: 2025-11-09
**Çok dilli ve çok şehirli** - Multilingual & Multi-city
