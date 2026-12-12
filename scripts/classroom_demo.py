"""수업용 두 판본으로 일반 응답, 스트림, 감사 기록을 재현합니다."""
from __future__ import annotations

import argparse
import json
import os
import tempfile
import sys
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from fastapi.testclient import TestClient

from finrag.api import audit, main


FIXTURE = ROOT / "data/examples/s07/notice_period.json"
AUDIT_LOG = ROOT / "logs/classroom-audit.jsonl"
NOTICE = "교육용 고정 예시입니다. 약관 원문과 시행일을 확인하세요."


class ClassroomGraph:
    """선정한 질문과 기준일로 두 교육 표본 중 한 판을 고릅니다."""

    def __init__(self, data):
        self.data = data

    def select(self, state):
        if state["question"] == self.data["question"]:
            day = state.get("as_of") or ""
            for case in self.data["cases"]:
                if case["effective_from"] <= day and (not case["effective_to"] or day <= case["effective_to"]):
                    return case["answer_parts"], [case["source"]]
        return ["선정한 교육 표본에서 확인할 수 없습니다."], []

    def invoke(self, state, config=None):
        parts, hits = self.select(state)
        return {"answer": "".join(parts), "hits": hits, "notices": [NOTICE], "abstained": not hits}

    async def astream(self, state, stream_mode=None):
        parts, hits = self.select(state)
        yield "updates", {"rewrite": {"query": "사전 통지 기한"}}
        yield "messages", (SimpleNamespace(content="사전 통지 기한"), {"langgraph_node": "rewrite"})
        yield "updates", {"retrieve": {"hits": hits}}
        yield "messages", (SimpleNamespace(content="sufficient" if hits else "none"), {"langgraph_node": "grade"})
        yield "updates", {"grade": {"grade": "sufficient" if hits else "none"}}
        node = "answer" if hits else "abstain"
        for part in parts:
            yield "messages", (SimpleNamespace(content=part), {"langgraph_node": node})
        yield "updates", {node: {"answer": "".join(parts), "abstained": not hits, "notices": [NOTICE]}}


def request(client, route, question, day):
    return client.post(route, json={"question": question, "as_of": day},
                       headers={"X-API-Key": main.s.api_key})


def save_result(name, value):
    folder = ROOT / "results"
    folder.mkdir(exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=folder, delete=False) as f:
        json.dump(value, f, ensure_ascii=False, indent=2)
        f.write("\n")
        tmp = f.name
    os.replace(tmp, folder / name)


def show_ask(client, question):
    records = []
    for day in ("2021-05-01", "2025-05-01"):
        response = request(client, "/ask", question, day)
        response.raise_for_status()
        body = response.json()
        source = body["sources"][0]
        audit_rows = [json.loads(row) for row in AUDIT_LOG.read_text(encoding="utf-8").splitlines()]
        rec = next(row for row in reversed(audit_rows) if row["request_id"] == body["request_id"])
        assert source["chunk_id"] in rec["cited_chunk_ids"] and "question" not in rec
        print(f"POST /ask → {response.status_code} | basis_date={body['basis_date']}")
        print(f"answer={body['answer']}")
        print(f"source={source['chunk_id']} | 시행 {source['effective_from']} | {source['page_start']}쪽")
        print(f"excerpt={source['excerpt']}")
        print(f"response.request_id={body['request_id']}")
        print(f"audit.request_id={rec['request_id']} | 질문 원문 저장={'question' in rec}")
        print(f"policy_version={body['policy_version']} | usage={body['usage']}")
        records.append(body)
    save_result("classroom_ask.json", records)


def show_stream(client, question):
    response = request(client, "/ask/stream", question, "2025-05-01")
    response.raise_for_status()
    print(f"POST /ask/stream → {response.status_code} | {response.headers['content-type']}")
    kind = None
    events = []
    for line in response.iter_lines():
        if line.startswith("event: "):
            kind = line[7:]
        elif line.startswith("data: "):
            print(f"{kind} {line[6:]}")
            events.append({"event": kind, "data": json.loads(line[6:])})
            if kind == "error":
                raise SystemExit("실습 2의 stream_graph를 완성한 뒤 다시 실행하세요.")
    save_result("classroom_stream.json", events)


def show_ops(client, question):
    health = client.get("/health")
    print(f"GET /health → {health.status_code} | points={health.json()['points']} (고정 표본)")
    denied = client.post("/ask", json={"question": question})
    print(f"POST /ask 키 생략 → {denied.status_code} | {denied.json()['detail']}")
    invalid = request(client, "/ask", question, "2025-02-30")
    print(f"POST /ask 존재하지 않는 기준일 → {invalid.status_code}")


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["ask", "stream", "ops"])
    args = parser.parse_args()
    data = json.loads(FIXTURE.read_text(encoding="utf-8"))
    # 이 명령은 별도 프로세스에서 종료됩니다. 호스팅 서버의 모델·로그 설정을 바꾸지 않습니다.
    main._graph = ClassroomGraph(data)
    main.qdrant.count = lambda: len(data["cases"])
    main.s.llm_model_main = "classroom-fixture"
    AUDIT_LOG.parent.mkdir(exist_ok=True)
    audit.log_path = lambda: AUDIT_LOG
    print("출처: 약관 두 판본에서 발췌한 고정 입력 | 실제 FastAPI 경로 | 모델 호출 0회")
    print(f"질문: {data['question']}")
    with TestClient(main.app) as client:
        {"ask": show_ask, "stream": show_stream, "ops": show_ops}[args.mode](client, data["question"])


if __name__ == "__main__":
    run()
