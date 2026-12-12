"""OpenRouter calls used by the executor, the judge and the reason check.

The key comes from the environment variable OPENROUTER_API_KEY.
"""

import json
import os
import time

import requests

URL = 'https://openrouter.ai/api/v1/chat/completions'
TRANSIENT = {408, 429, 500, 502, 503, 504, 520, 522, 524, 529}


def _headers():
    return {'Authorization': f"Bearer {os.environ['OPENROUTER_API_KEY']}", 'Content-Type': 'application/json'}


def balance():
    """Credit left on the account, in dollars. The account is shared with other keys, so this number also falls
    with their use."""
    r = requests.get('https://openrouter.ai/api/v1/credits', headers=_headers(), timeout=30)
    r.raise_for_status()
    d = r.json()['data']
    return d['total_credits'] - d['total_usage']


def api_key():
    """Total use and remaining limit of this project's key, in dollars. This is the cost measure that counts."""
    r = requests.get('https://openrouter.ai/api/v1/key', headers=_headers(), timeout=30)
    r.raise_for_status()
    d = r.json()['data']
    return d['usage'], d.get('limit_remaining')


def call(model, messages, max_tokens=4000, attempts=5, **extra):
    """One call. Retries only on transient errors. Returns the text, the reasoning (if any) and the usage with cost."""
    body = {'model': model, 'messages': messages, 'max_tokens': max_tokens, 'usage': {'include': True}, **extra}
    last = None
    for t in range(attempts):
        try:
            r = requests.post(URL, headers=_headers(), json=body, timeout=300)
        except requests.RequestException as e:
            last = repr(e)
            time.sleep(3 * 2 ** t)
            continue
        if r.status_code in TRANSIENT:
            last = f'{r.status_code} {r.text[:300]}'
            time.sleep(3 * 2 ** t)
            continue
        if r.status_code != 200:
            raise RuntimeError(f'{model}: {r.status_code} {r.text[:500]}')
        d = r.json()
        if 'error' in d or not d.get('choices'):
            last = json.dumps(d.get('error', d))[:300]
            time.sleep(3 * 2 ** t)
            continue
        m = d['choices'][0]['message']
        return {'text': m.get('content') or '',
                'reasoning': m.get('reasoning'),
                'end': d['choices'][0].get('finish_reason'),
                'usage': d.get('usage', {}),
                'model': d.get('model'),
                'provider': d.get('provider'),
                'id': d.get('id')}
    raise RuntimeError(f'{model}: failed {attempts} times, last error: {last}')


def extract_json(text):
    """The first JSON object or list in the text, accepting code fences. None if there is none."""
    text = text.strip()
    for opening, closing in (('{', '}'), ('[', ']')):
        i, j = text.find(opening), text.rfind(closing)
        if i != -1 and j > i:
            try:
                return json.loads(text[i:j + 1])
            except json.JSONDecodeError:
                pass
    return None
