# BatchDAG

BatchDAG turns a set of tasks and their dependencies into a deterministic parallel execution plan. Tasks in the same batch can run together; wait for one batch to finish before starting the next. The tool only plans tasks. It does not run commands or access the network.

## Example

Save `tasks.json`:

```json
{"publish": ["review", "test"], "test": ["build"], "review": ["build"], "build": []}
```

Run `python batchdag.py tasks.json` to get:

```json
[["build"], ["review", "test"], ["publish"]]
```

Use `-` instead of a filename to read JSON from stdin. Output is JSON. Invalid input, missing dependencies and cycles are reported on stderr with exit code 2. A cycle message names all remaining blocked tasks, which may include downstream tasks. Repeated dependency edges are treated as one edge.

Requires Python 3.9+ and has no third-party dependencies. Run tests with `python -m unittest -v`.
