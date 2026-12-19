"""Plan parallel task batches from explicit dependencies."""
import argparse
import json
from pathlib import Path
import sys


def waves(graph):
    """Return sorted batches of tasks that can run in parallel."""
    if not isinstance(graph, dict):
        raise ValueError('expected a JSON object of task names and dependency lists')
    outgoing = {task: [] for task in graph}
    counts = {}
    for task, deps in graph.items():
        if not isinstance(task, str) or not task.strip():
            raise ValueError('task names must be non-empty strings')
        if not isinstance(deps, list) or any(not isinstance(d, str) for d in deps):
            raise ValueError(f'{task!r}: expected a list of dependency names')
        unique = set(deps)
        unknown = sorted(unique - graph.keys())
        if unknown:
            raise ValueError(f'{task!r}: unknown dependencies: {", ".join(unknown)}')
        counts[task] = len(unique)
        for dep in unique:
            outgoing[dep].append(task)
    batch = sorted(task for task in graph if counts[task] == 0)
    result = []
    completed = 0
    while batch:
        result.append(batch)
        completed += len(batch)
        ready = []
        for task in batch:
            for child in outgoing[task]:
                counts[child] -= 1
                if counts[child] == 0:
                    ready.append(child)
        batch = sorted(ready)
    if completed != len(graph):
        blocked = sorted(task for task, count in counts.items() if count)
        raise ValueError(f'cycle detected; blocked tasks: {", ".join(blocked)}')
    return result


def unique_object(pairs):
    result = {}
    for name, value in pairs:
        if name in result:
            raise ValueError(f'duplicate task: {name!r}')
        result[name] = value
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', help='UTF-8 JSON file, or - to read stdin')
    args = parser.parse_args(argv)
    try:
        raw = sys.stdin.read() if args.source == '-' else Path(args.source).read_text(encoding='utf-8')
        result = waves(json.loads(raw, object_pairs_hook=unique_object))
    except (OSError, ValueError) as error:
        print(f'batchdag: {error}', file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
