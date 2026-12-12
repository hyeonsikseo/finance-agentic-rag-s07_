"""실습 결과를 읽어 문항과 오류를 먼저 확인하고, 같은 질문끼리 비교합니다."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read_report(path, expected):
    report = json.loads(path.read_text(encoding="utf-8"))
    rows = report["rows"]
    print(f"\n{path.name} · {report['generated_at']} · {report['llm']}")
    errors = [r for r in rows if r.get("error")]
    print(f"문항 {len(rows)}개 · 오류 {len(errors)}건")
    if [r["id"] for r in rows] != expected or report["n"] != len(expected):
        raise ValueError("기대한 문항 수 또는 순서가 다릅니다.")
    if errors:
        first = errors[0]
        raise ValueError(f"{first['id']}에서 실행이 멈췄습니다. {first['error']}")
    return report


def describe(report):
    rows = report["rows"]
    scores = report["overall"]
    print(f"5위 안에 정답 {sum(r['recall@5'] > 0 for r in rows)}/{len(rows)} · "
          f"문항당 평균 {scores['latency_ms_avg'] / 1000:.2f}초")
    if report["llm"] == "fake" or report.get("warning"):
        print("연습용 모델 또는 실행 경고가 있습니다. 검색 결과와 경로만 읽으세요.")
        return
    answerable = [r for r in rows if r["answerable"]]
    print(f"답변 {sum(r['answered'] is True for r in rows)}/{len(rows)} · "
          f"오거절 {sum(r['answered'] is False for r in answerable)}/{len(answerable)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", type=Path, nargs="+")
    files = parser.parse_args().files
    if len(files) not in (1, 2):
        parser.error("전체 결과 하나 또는 상한별 결과 두 개를 순서대로 넣으세요.")
    pair = len(files) == 2
    expected = [f"S{i:02d}" for i in range(1, 11 if pair else 41)]
    try:
        reports = [read_report(path, expected) for path in files]
        if pair:
            a, b = reports
            if not a.get("comparison_id") or a["comparison_id"] != b.get("comparison_id"):
                raise ValueError("같은 비교 실행에서 만든 두 파일을 선택하세요.")
            if [a.get("max_retries"), b.get("max_retries")] != [0, 2] or a["llm"] != b["llm"]:
                raise ValueError("상한 0회와 2회, 동일 모델인지 확인하세요.")
        for path, report in zip(files, reports):
            print(f"\n{path.name}")
            describe(report)
        questions = {r["id"]: r["question"] for r in
                     (json.loads(line) for line in (ROOT / "data/golden/seed_golden.jsonl").read_text(encoding="utf-8").splitlines() if line.strip())}
        if pair:
            a, b = reports
            for left, right in zip(a["rows"], b["rows"]):
                print(f"{questions[left['id']]} ({left['id']})")
                for cap, row in ((0, left), (2, right)):
                    print(f"  상한 {cap} · 판정 {row.get('grade')} · 재검색 {row.get('retry_count')} · 답변 기록 {row.get('answered')}")
                    print(f"    마지막 문장 {row.get('answer') or '문장 없음'}")
        else:
            for row in reports[0]["rows"]:
                if row["id"] in ("S39", "S40"):
                    print(f"\n{questions[row['id']]} ({row['id']})")
                    print(f"판정 {row.get('grade')} · 재검색 {row.get('retry_count')} · {row.get('trace')}")
                    print(f"찾은 근거 {row.get('chunk_ids')}")
                    print(f"계산 {row.get('calc')}\n마지막 문장 기록 {row.get('answer')}")
    except (OSError, KeyError, TypeError, ValueError) as problem:
        print(f"확인할 내용: {problem}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
