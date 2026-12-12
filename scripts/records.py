"""Reading and writing records as compressed JSON Lines (.jsonl.gz), one line per episode.

Each write appends a gzip member to the end of the file, and gzip.open reads the members in sequence.
"""

import gzip
import json
import threading

_lock = threading.Lock()


def read(path):
    if not path.exists():
        return []
    with gzip.open(path, 'rt', encoding='utf-8') as f:
        return [json.loads(line) for line in f if line.strip()]


def append(path, record):
    with _lock:
        path.parent.mkdir(parents=True, exist_ok=True)
        with gzip.open(path, 'at', encoding='utf-8') as f:
            f.write(json.dumps(record, ensure_ascii=False) + '\n')


def episodes(folder):
    """A run's episode files, without the judge's."""
    return [p for p in sorted(folder.glob('*/*.jsonl.gz')) if not p.name.endswith('.judge.jsonl.gz')]


def judge_file(path):
    return path.with_name(path.name.replace('.jsonl.gz', '.judge.jsonl.gz'))
