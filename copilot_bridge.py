#!/usr/bin/env python3
"""Bridge from GitHub Copilot in VS Code to this codebase using free models."""
import sys
import os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from bot.ai.copilot_bridge import CopilotBridge
from bot.ai.github_models_client import GitHubModelsClient
from bot.ai.models import fetch_openrouter_free_models, get_best_free_model, get_available_providers


def main():
    print("=== GitHub Copilot Bridge for JobBot ===\n")
    
    print("Available free models from OpenRouter:")
    models = fetch_openrouter_free_models()
    for i, m in enumerate(models[:10], 1):
        print(f"  {i}. {m['id']} - {m['name']}")
    
    print("\n=== Configuration ===")
    providers = get_available_providers()
    for p in providers:
        status = "? configured" if p['has_key'] else "? not configured"
        print(f"  {p['name']}: {status} ({p['base_url']})")
    
    print("\n=== Bridge Usage ===")
    print("  from bot.ai.copilot_bridge import CopilotBridge")
    print("  bridge = CopilotBridge()  # uses best free model")
    print("  response = bridge.analyze_codebase('explain this project')")
    print("\n  # Or use GitHub Models directly")
    print("  from bot.ai.github_models_client import GitHubModelsClient")
    print("  client = GitHubModelsClient()  # uses GITHUB_TOKEN if available")
    print("  response = client.chat_completion([{'role': 'user', 'content': 'hello'}])")
    
    print(f"\nBest free model: {get_best_free_model()}")
    
    try:
        bridge = CopilotBridge()
        print("\n=== Testing Bridge ===")
        result = bridge.chat([{"role": "user", "content": "Say 'Bridge connected successfully'"}])
        print(f"Response: {result}")
    except Exception as e:
        print(f"\nNote: {e}")
        print("Set environment variables like OPENROUTER_API_KEY to use free models.")


if __name__ == "__main__":
    main()
