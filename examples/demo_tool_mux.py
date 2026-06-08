from __future__ import annotations

import asyncio
from pprint import pprint

from agent_toolmux import ToolMux, ToolRegistry


def search_papers(topic: str, max_results: int = 5) -> list[dict[str, object]]:
    return [
        {
            "id": index + 1,
            "title": f"{topic} paper {index + 1}",
            "score": round(0.95 - index * 0.05, 2),
        }
        for index in range(max_results)
    ]


def list_accepted_papers() -> list[dict[str, object]]:
    return [
        {"id": 101, "title": "Accepted agent paper"},
        {"id": 102, "title": "Accepted retrieval paper"},
    ]


def accept_paper(paper_id: int) -> dict[str, object]:
    return {"paper_id": paper_id, "status": "accepted"}


def broken_tool() -> None:
    raise RuntimeError("demo failure from broken_tool")


async def main() -> None:
    registry = ToolRegistry()
    registry.register("search_papers", search_papers, "Fake paper search", read_only=True)
    registry.register("list_accepted_papers", list_accepted_papers, "Fake accepted list", read_only=True)
    registry.register("accept_paper", accept_paper, "Fake mutating accept", read_only=False)
    registry.register("broken_tool", broken_tool, "Raises an exception", read_only=False)

    mux = ToolMux(registry=registry, max_concurrency=2)

    print("\n1. Single call")
    pprint(await mux.call("search_papers", {"topic": "LLM agent", "max_results": 2}))

    print("\n2. Parallel with partial failure")
    pprint(
        await mux.parallel(
            [
                {"tool": "search_papers", "arguments": {"topic": "RAG", "max_results": 1}},
                {"tool": "broken_tool", "arguments": {}},
                {"tool": "not_exists", "arguments": {}},
                {"tool": "list_accepted_papers", "arguments": {}},
            ]
        )
    )

    print("\n3. Batch with one tool and many argument sets")
    pprint(
        await mux.batch(
            "search_papers",
            [
                {"topic": "agent memory", "max_results": 1},
                {"topic": "tool use", "max_results": 1},
            ],
        )
    )

    print("\n4. Read-only cache hit")
    args = {"topic": "cache demo", "max_results": 1}
    pprint(await mux.call("search_papers", args))
    pprint(await mux.call("search_papers", {"max_results": 1, "topic": "cache demo"}))
    pprint(mux.cache.stats())

    print("\n5. Mutating tool is not cached")
    pprint(await mux.call("accept_paper", {"paper_id": 42}))
    pprint(await mux.call("accept_paper", {"paper_id": 42}))
    pprint(mux.cache.stats())


if __name__ == "__main__":
    asyncio.run(main())
