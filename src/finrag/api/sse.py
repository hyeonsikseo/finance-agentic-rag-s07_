# -*- coding: utf-8 -*-
"""SSE 이벤트 — 7회차 실습 2.

LangGraph 의 astream 은 노드 실행(updates)과 토큰(messages)을 함께 흘려보낸다. 그대로 클라이언트에
주면 rewrite · grade 노드가 만드는 토큰까지 화면에 찍힌다. 답변 노드(answer · abstain)의 토큰만 골라낸다.

이벤트 다섯: node_start(노드가 처음 시작될 때 한 번) | citation(hits 가 생겼을 때, 상위 8개) |
token(답변 노드의 글자) | done(끝. request_id · answer · abstained · notices) | error(스트림 중 예외)
"""
from __future__ import annotations

import json
from collections.abc import AsyncIterator
from typing import Any

ANSWER_NODES = {"answer", "abstain"}


def event(kind: str, data: Any) -> dict:
    return {"event": kind, "data": json.dumps(data, ensure_ascii=False)}


async def stream_graph(graph, state: dict, *, request_id: str) -> AsyncIterator[dict]:
    """실습 2. graph.astream(state, stream_mode=["updates", "messages"]) 를 이벤트로 바꾼다.

    - updates 모드: {노드이름: 바뀐 키들}. 노드가 처음 나오면 node_start 를 한 번만 보낸다(seen_nodes).
      바뀐 키에 hits 가 있으면 citation(chunk_id · doc_id · article · page_start, 상위 8개).
      바뀐 키는 final 에 모아 둔다. 마지막 done 이 여기서 answer · abstained · notices 를 읽는다.
    - messages 모드: (메시지 조각, 메타). 메타의 langgraph_node 가 ANSWER_NODES 에 있을 때만 token.
      답변 노드의 토큰은 그 노드의 updates 보다 먼저 도착하므로, 처음 보는 노드면 node_start 를 먼저 보낸다.
    - 끝에 done. 예외가 나면 error 이벤트(연결만 끊으면 클라이언트가 원인을 모른다).
    테스트는 tests/test_api.py 의 실습 2 다섯. 모두 가짜 그래프라 LLM 없이 돈다.
    """
    seen_nodes: set[str] = set()
    final: dict = {}
    try:
        async for mode, chunk in graph.astream(state, stream_mode=["updates", "messages"]):
            if mode == "updates":
                for node, payload in chunk.items():
                    if node not in seen_nodes:
                        seen_nodes.add(node)
                        yield event("node_start", {"node": node})
                    if isinstance(payload, dict):
                        final.update(payload)
                        if payload.get("hits"):
                            yield event("citation", [
                                {"chunk_id": h["chunk_id"], "doc_id": h.get("doc_id", ""),
                                 "article": h.get("article", ""),
                                 "page_start": h.get("page_start", 0)}
                                for h in payload["hits"][:8]])
            elif mode == "messages":
                msg, meta = chunk
                node = meta.get("langgraph_node")
                # 실습 2: answer·abstain의 내용 있는 조각만 보냅니다.
                # 이 노드를 처음 보면 node_start를 먼저, 그다음 token을 보냅니다.
                raise NotImplementedError("실습 2: 고객에게 보낼 조각을 골라 주세요")
        yield event("done", {"request_id": request_id,
                             "abstained": bool(final.get("abstained")),
                             "answer": final.get("answer", ""),
                             "notices": final.get("notices", [])})
    except Exception as e:  # 스트림 중 실패도 이벤트로 알린다. 연결만 끊으면 원인을 모른다.
        yield event("error", {"message": f"{type(e).__name__}: {e}"})
