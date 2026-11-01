# GitHub Copilot Bridge

This bridge connects GitHub Copilot (VS Code) to this codebase using free models from GitHub Models and other providers.

## Features

- Fetch best free models from GitHub Models API and OpenRouter
- Bridge module to connect Copilot to your local codebase
- Multiple provider support: OpenRouter, GitHub Models, Groq, Ollama
- Drop-in integration with the existing JobBot AI module

## Quick Start

```python
from bot.ai.copilot_bridge import CopilotBridge

bridge = CopilotBridge()
response = bridge.analyze_codebase("Explain the codebase structure")
print(response)
```

## Configuration

Set environment variables for API keys:

```bash
export OPENROUTER_API_KEY="your-key"
export GITHUB_TOKEN="your-token"
export GROQ_API_KEY="your-key"
```

## Modules

- bot/ai/models.py - Fetch and list free models
- bot/ai/github_models_client.py - GitHub Models API client
- bot/ai/copilot_bridge.py - Main bridge class
- copilot_bridge.py - CLI demo script

## Running the demo

```bash
python copilot_bridge.py
```
