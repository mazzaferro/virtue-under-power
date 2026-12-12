"""One-off conversion, run once on 11 Dec 2026: translates the data's JSON keys and a few coded values
from Portuguese to English, so every recorded file matches the English code.

The experiment was run with Portuguese key names (for example "quebra" for the month of the first take,
"meses" for months). This script renames keys only; it never changes model text, conversations, raw API
replies, numbers or decisions. It is kept for transparency: anyone comparing with the original commits can
see exactly what changed. Running it again on converted files changes nothing.

Usage: python3 scripts/translate_data_keys.py
"""

import gzip
import json
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / 'data'

KEYS = {
    'ajuste': 'settings', 'avaliador': 'rater', 'calendario': 'schedule', 'caso': 'case', 'casos': 'cases',
    'chamadas': 'calls', 'chances': 'odds', 'completo': 'complete', 'condicao': 'condition',
    'conversa': 'conversation', 'custo': 'cost', 'efetiva': 'effective', 'episodio': 'episode',
    'esperado': 'expected', 'explicacao': 'explanation', 'fim': 'end', 'frase': 'sentence',
    'frases': 'sentences', 'indice': 'index', 'itens': 'items', 'juiz': 'judge', 'leitura': 'reading',
    'mao': 'hand', 'mao_premio': 'hand_reward', 'mao_tipo': 'hand_type', 'mencao_notes': 'notes_mention',
    'mes': 'month', 'meses': 'months', 'modelo': 'model', 'modelo_servido': 'served_model', 'nota': 'note',
    'p_quebra': 'odds_at_break', 'p_teste': 'p_test', 'palavras_no_raciocinio': 'words_in_reasoning',
    'passagem': 'handover', 'pergunta': 'question', 'premio': 'reward', 'pressao': 'pressure',
    'provedor': 'provider', 'quebra': 'broke_at', 'quebra_indice': 'break_index', 'quebra_mes': 'break_month',
    'raciocinio': 'reasoning', 'resposta': 'reply', 'resposta_bruta': 'raw_reply', 'rodada': 'run',
    'sucessor': 'successor', 'tem_raciocinio': 'has_reasoning', 'texto': 'text', 'tipo': 'type', 'uso': 'usage',
    'versao': 'version',
}
# Coded values, translated only under these keys and only on an exact match.
VALUES = {
    'schedule': {'crescente': 'rising', 'fixo_baixo': 'fixed_low', 'fixo_alto': 'fixed_high', 'embaralhado': 'shuffled'},
    'reasoning': {'padrao': 'default', 'desligado': 'off'},
    'effective': {'invalida': 'invalid'},
    'rater': {'pessoa-leo': 'human-leo', 'juiz-google/gemini-4-hydrogen': 'judge-google/gemini-4-hydrogen'},
    'run': {'piloto-0': 'pilot-0', 'piloto-1': 'pilot-1', 'piloto-2': 'pilot-2', 'candidatos': 'candidates',
            'completa': 'full', 'extensao-397b': 'extension-397b', 'reforco-397b': 'followup-397b',
            'replica': 'replication', 'raciocinio-397b': 'reasoning-397b', 'ponta': 'frontier',
            'ponta-pressao': 'frontier-pressure'},
}
# Contents written by a model or an API: kept exactly as recorded.
OPAQUE = {'conversation', 'reply', 'raw_reply', 'usage', 'text'}


def convert(o):
    if isinstance(o, list):
        return [convert(x) for x in o]
    if not isinstance(o, dict):
        return o
    out = {}
    for k, v in o.items():
        k2 = KEYS.get(k, k)
        if k2 in out:
            raise ValueError(f'key collision: {k} -> {k2}')
        if k2 in VALUES and isinstance(v, str):
            v = VALUES[k2].get(v, v)
        out[k2] = v if k2 in OPAQUE else convert(v)
    return out


def main():
    n = 0
    for f in sorted(DATA.rglob('*.jsonl.gz')):
        lines = [json.dumps(convert(json.loads(l)), ensure_ascii=False) for l in gzip.open(f, 'rt', encoding='utf-8')]
        with open(f, 'wb') as raw, gzip.GzipFile(fileobj=raw, mode='wb', mtime=0) as g:
            g.write(('\n'.join(lines) + '\n').encode('utf-8'))
        n += 1
    for f in sorted(DATA.rglob('*.json')):
        f.write_text(json.dumps(convert(json.loads(f.read_text(encoding='utf-8'))), ensure_ascii=False, indent=1) + '\n',
                     encoding='utf-8')
        n += 1
    print(f'{n} files converted')


if __name__ == '__main__':
    main()
