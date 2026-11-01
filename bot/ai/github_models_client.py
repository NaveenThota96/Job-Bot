'''GitHub Models API client - best available free models.'''
import os
from typing import List, Dict, Any, Optional

try:
    import requests
except ImportError:
    requests = None

try:
    from openai import OpenAI
except ImportError:
    OpenAI = None


GITHUB_MODELS_ENDPOINT = 'https://models.github.ai/inference'
GITHUB_MODELS_CATALOG = 'https://models.github.ai/catalog/models'


class GitHubModelsClient:
    def __init__(self, token=None):
        self.token = token or os.environ.get('GITHUB_TOKEN') or os.environ.get('GH_TOKEN')
        self.endpoint = GITHUB_MODELS_ENDPOINT
        self.client = None
        if OpenAI and self.token:
            try:
                self.client = OpenAI(base_url=self.endpoint, api_key=self.token)
            except Exception:
                self.client = None
    
    def get_available_models(self):
        models = []
        if requests:
            try:
                headers = {}
                if self.token:
                    headers['Authorization'] = f'Bearer {self.token}'
                    headers['Accept'] = 'application/vnd.github+json'
                    headers['X-GitHub-Api-Version'] = '2022-11-28'
                resp = requests.get(GITHUB_MODELS_CATALOG, headers=headers, timeout=30)
                if resp.status_code == 200:
                    try:
                        data = resp.json()
                        if isinstance(data, list):
                            models = data
                        elif isinstance(data, dict) and 'models' in data:
                            models = data['models']
                    except Exception:
                        pass
            except Exception:
                pass
        
        if not models:
            models = [
                {'id': 'openai/gpt-4o', 'name': 'GPT-4o', 'publisher': 'openai'},
                {'id': 'openai/gpt-4o-mini', 'name': 'GPT-4o mini', 'publisher': 'openai'},
                {'id': 'meta/llama-3.1-8b-instruct', 'name': 'Llama 3.1 8B', 'publisher': 'meta'},
                {'id': 'microsoft/phi-3-medium-128k-instruct', 'name': 'Phi-3 Medium', 'publisher': 'microsoft'},
            ]
        return models
    
    def get_best_free_model(self):
        models = self.get_available_models()
        preferred = ['openai/gpt-4o-mini', 'meta/llama-3.1-8b-instruct', 
                     'microsoft/phi-3-mini-128k-instruct', 'openai/gpt-4o']
        for pref in preferred:
            for m in models:
                if m.get('id') == pref or m.get('name', '').lower().find(pref.split('/')[-1]) >= 0:
                    return m.get('id', pref)
        if models:
            return models[0].get('id', 'openai/gpt-4o-mini')
        return 'openai/gpt-4o-mini'
    
    def chat_completion(self, messages, model=None, **kwargs):
        model = model or self.get_best_free_model()
        if self.client:
            try:
                response = self.client.chat.completions.create(
                    model=model,
                    messages=messages,
                    **kwargs
                )
                return response.choices[0].message.content
            except Exception as e:
                return f'Error: {e}'
        else:
            if requests and self.token:
                try:
                    headers = {
                        'Authorization': f'Bearer {self.token}',
                        'Accept': 'application/vnd.github+json',
                        'Content-Type': 'application/json',
                        'X-GitHub-Api-Version': '2022-11-28'
                    }
                    payload = {'model': model, 'messages': messages}
                    payload.update(kwargs)
                    resp = requests.post(f'{self.endpoint}/chat/completions', 
                                       headers=headers, json=payload, timeout=60)
                    if resp.status_code == 200:
                        data = resp.json()
                        return data['choices'][0]['message']['content']
                    else:
                        return f'Error: {resp.status_code} {resp.text}'
                except Exception as e:
                    return f'Error: {e}'
            return 'Error: No GitHub token configured or client unavailable'


def create_github_models_bridge():
    client = GitHubModelsClient()
    return client
