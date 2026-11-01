'''Fetch and manage available free models.'''
import os
import requests

FREE_MODEL_PROVIDERS = {
    'openrouter': {
        'base_url': 'https://openrouter.ai/api/v1',
        'models_url': 'https://openrouter.ai/api/v1/models',
        'env_key': 'OPENROUTER_API_KEY',
    },
    'github_models': {
        'base_url': 'https://models.github.ai/inference',
        'models_url': 'https://models.github.ai/catalog/models',
        'env_key': 'GITHUB_TOKEN',
    },
    'groq': {
        'base_url': 'https://api.groq.com/openai/v1',
        'models_url': 'https://api.groq.com/openai/v1/models',
        'env_key': 'GROQ_API_KEY',
    },
}


def fetch_openrouter_free_models():
    try:
        resp = requests.get('https://openrouter.ai/api/v1/models', timeout=30)
        resp.raise_for_status()
        data = resp.json()
        models = data.get('data', [])
        free_models = []
        for m in models:
            model_id = m.get('id', '')
            pricing = m.get('pricing', {})
            prompt_price = pricing.get('prompt', '1')
            if model_id.endswith(':free') or prompt_price == '0' or prompt_price == 0:
                free_models.append({
                    'id': model_id,
                    'name': m.get('name', model_id),
                    'provider': 'openrouter',
                    'context_length': m.get('context_length'),
                    'pricing': pricing
                })
        preferred = ['google/gemma-4-31b-it:free', 'nvidia/nemotron-3.5-super-vl:free',
                     'nvidia/nemotron-3.5-lightning:free', 'google/gemma-4-26b-a4b-it:free']
        sorted_models = []
        for pref in preferred:
            for fm in free_models:
                if fm['id'] == pref:
                    sorted_models.append(fm)
                    break
        for fm in free_models:
            if fm not in sorted_models:
                sorted_models.append(fm)
        return sorted_models
    except Exception as e:
        return [{'id': 'google/gemma-4-31b-it:free', 'name': 'Google Gemma 4 31B (free)', 'provider': 'openrouter'}]


def get_best_free_model():
    models = fetch_openrouter_free_models()
    if models:
        return models[0]['id']
    return 'google/gemma-4-31b-it:free'


def get_available_providers():
    providers = []
    for name, config in FREE_MODEL_PROVIDERS.items():
        key = os.environ.get(config['env_key'])
        if key:
            providers.append({'name': name, 'has_key': True, 'base_url': config['base_url']})
        else:
            providers.append({'name': name, 'has_key': False, 'base_url': config['base_url']})
    return providers
