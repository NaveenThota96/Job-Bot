'''Bridge between GitHub Copilot and local codebase using free models.'''
import os
from openai import OpenAI

try:
    from bot.ai.models import get_best_free_model, get_available_providers, fetch_openrouter_free_models
except Exception:
    def get_best_free_model():
        return 'google/gemma-4-31b-it:free'
    def get_available_providers():
        return []
    def fetch_openrouter_free_models():
        return [{'id': 'google/gemma-4-31b-it:free', 'name': 'Google Gemma 4 31B (free)'}]


class CopilotBridge:
    def __init__(self, provider='openrouter', model=None):
        self._load_dotenv()
        self.provider = provider
        self.model = model or get_best_free_model()
        self.client = self._create_client()
    
    def _load_dotenv(self):
        try:
            from dotenv import load_dotenv
            load_dotenv()
        except Exception:
            pass
    
    def _create_client(self):
        self._load_dotenv()
        if self.provider == 'openrouter':
            api_key = os.environ.get('OPENROUTER_API_KEY') or os.environ.get('OPEN_ROUTER_API_KEY')
            if not api_key:
                raise ValueError('OPENROUTER_API_KEY required. Get one at https://openrouter.ai/keys')
            return OpenAI(base_url='https://openrouter.ai/api/v1', api_key=api_key)
        elif self.provider == 'github_models':
            api_key = os.environ.get('GITHUB_TOKEN') or os.environ.get('GH_TOKEN')
            if not api_key:
                raise ValueError('GITHUB_TOKEN required for GitHub Models')
            return OpenAI(base_url='https://models.github.ai/inference', api_key=api_key)
        elif self.provider == 'groq':
            api_key = os.environ.get('GROQ_API_KEY')
            if not api_key:
                raise ValueError('GROQ_API_KEY required for Groq')
            return OpenAI(base_url='https://api.groq.com/openai/v1', api_key=api_key)
        elif self.provider == 'ollama':
            return OpenAI(base_url='http://localhost:11434/v1', api_key='ollama')
        else:
            raise ValueError('Unknown provider: ' + str(self.provider))
    
    def chat(self, messages, **kwargs):
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                **kwargs
            )
            return response.choices[0].message.content
        except Exception as e:
            error_str = str(e)
            if '429' in error_str or 'rate' in error_str.lower():
                if self.provider == 'openrouter':
                    models = fetch_openrouter_free_models()
                    for m in models:
                        if m['id'] == self.model:
                            continue
                        try:
                            response = self.client.chat.completions.create(
                                model=m['id'],
                                messages=messages,
                                **kwargs
                            )
                            self.model = m['id']
                            return response.choices[0].message.content
                        except Exception:
                            continue
            return 'Error: ' + str(e)
    
    def analyze_codebase(self, query, context=''):
        messages = [
            {'role': 'system', 'content': 'You are an expert code assistant helping analyze and work with this codebase. Be concise and practical.'},
            {'role': 'user', 'content': f'Codebase context:\n{context}\n\nQuery: {query}'}
        ]
        return self.chat(messages)
    
    def generate_fix(self, issue, code):
        messages = [
            {'role': 'system', 'content': 'You are a coding assistant. Fix the issue in the provided code. Return only the fixed code with minimal explanation.'},
            {'role': 'user', 'content': f'Issue: {issue}\n\nCode:\n{code}'}
        ]
        return self.chat(messages)
    
    def answer_question(self, question, resume_text='', job_description=''):
        messages = [
            {'role': 'system', 'content': 'You are helping with job applications. Answer screening questions professionally and concisely. If you cannot answer confidently, say SKIP.'},
            {'role': 'user', 'content': f'Resume: {resume_text[:2000]}\n\nJob: {job_description[:1500]}\n\nQuestion: {question}\n\nAnswer:'}
        ]
        result = self.chat(messages)
        if result and result.strip().upper().startswith('SKIP'):
            return None
        return result
