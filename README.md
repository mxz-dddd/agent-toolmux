# Agent ToolMux

Agent ToolMux is a lightweight Python tool-call multiplexing layer for AI agents. It provides a small internal orchestration layer for calling registered Python functions one at a time, concurrently, or in batches.

It is inspired by the tool-call multiplexing idea behind callmux, but it is not an MCP proxy and it does not implement MCP transport. It is meant for internal Python tool orchestration inside an agent application.

简短中文说明：Agent ToolMux 是一个受 callmux 思路启发的 Python 内部工具调度层，用于统一调度 Agent 项目里的本地函数工具；它不是完整的 MCP callmux。

## Features

- `ToolRegistry`: register Python functions with metadata and read-only policy.
- `ToolCache`: TTL + max-entry cache for explicitly read-only tools.
- `ToolMux.call()`: call one registered tool.
- `ToolMux.parallel()`: call multiple independent tools concurrently.
- `ToolMux.batch()`: call one tool with many argument sets.
- Read-only cache: cache only successful results from read-only tools.
- Partial failure: one failed child call does not fail the whole parallel or batch call.
- Sync/async compatibility: async tools are awaited; sync tools run via `asyncio.to_thread`.
- Concurrency limit: parallel and batch use `asyncio.Semaphore`.

## Architecture

```mermaid
flowchart TD
    A[Agent Application] --> B[ToolMux]
    B --> C[ToolRegistry]
    B --> D[ToolCache]
    B --> E[call / parallel / batch]
    C --> F[Python Tool Functions]
    F --> G[read-only tools]
    F --> H[mutating tools]
```

## Install

For local development, install in editable mode:

```bash
python -m venv .venv
.venv/bin/python -m pip install -U pip
.venv/bin/python -m pip install -e ".[dev]"
```

## Quick Example

```python
import asyncio
from agent_toolmux import ToolMux, ToolRegistry


def search_docs(query: str) -> list[str]:
    return [f"result for {query}"]


def write_note(text: str) -> dict[str, str]:
    return {"status": "written", "text": text}


async def main() -> None:
    registry = ToolRegistry()
    registry.register("search_docs", search_docs, read_only=True)
    registry.register("write_note", write_note, read_only=False)

    mux = ToolMux(registry=registry, max_concurrency=3)

    single = await mux.call("search_docs", {"query": "agent memory"})
    print(single)

    parallel = await mux.parallel([
        {"tool": "search_docs", "arguments": {"query": "tool use"}},
        {"tool": "write_note", "arguments": {"text": "hello"}},
        {"tool": "missing_tool", "arguments": {}},
    ])
    print(parallel["status"])
    print(parallel["failed_indexes"])


asyncio.run(main())
```

## Run the Demo

```bash
python examples/demo_tool_mux.py
```

The demo shows:

- single `call()`
- `parallel()` with partial failure
- `batch()`
- read-only cache hit
- mutating tool not cached
- unknown tool wrapped as a failed result

## Run Tests

```bash
python -m pytest tests
```

## Design Boundaries

Agent ToolMux intentionally stays small:

- It does not handle MCP transport.
- It is not an MCP proxy.
- It does not replace LangChain, LangGraph, or other agent frameworks.
- It only provides lightweight internal tool orchestration for Python functions.
- It does not decide whether a tool is safe to cache unless you register it as read-only or rely on the simple name-prefix heuristic.

## Relationship to Research Reading Agent

This package was extracted from the Research Reading Agent project as a reusable internal tool-call multiplexing layer.

## License

MIT
