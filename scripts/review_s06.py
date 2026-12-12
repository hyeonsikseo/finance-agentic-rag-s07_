"""보관한 실모델 결과를 읽고 일치도와 계산 도구 성적을 로컬에서 다시 계산한다."""
from __future__ import annotations

import json
import sys
from pathlib import Path

from calc_e2e import match

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from finrag.eval.judge import ITEMS, agreement

EXAMPLES = ROOT / "data/examples/s06"


def read(name: str) -> dict:
    return json.loads((EXAMPLES / f"{name}.json").read_text(encoding="utf-8"))


def main() -> int:
    judge = read("judge")
    calibration = read("judge_calibration")
    print("보관한 실모델 출력 재검토 · 추가 API 호출 0회")
    print(f"답변 채점 {judge['n']}문항 중 {judge['n_scored']}개 채점, {judge['n_refused']}개 거절로 제외")
    pairs = calibration["rows"]
    try:
        scores = agreement([r["judge_total"] for r in pairs], [r["human_total"] for r in pairs])
    except NotImplementedError:
        print("실습 2의 agreement 함수를 작성한 뒤 다시 실행하세요.")
        return 1
    for r in pairs:
        if r["id"] in {"S02", "S06"}:
            model = "+".join(str(r["judge"][k]) for k in ITEMS)
            human = "+".join(str(r["human"][k]) for k in ITEMS)
            print(f"{r['id']} 모델 {model}={r['judge_total']} / 사람 {human}={r['human_total']}")
            print("  모델이 남긴 이유:", r["reason"])
    signed = sum(r["judge_total"] - r["human_total"] for r in pairs) / len(pairs)
    print(f"{scores['n']}쌍 · 완전 일치 {scores['exact']:.1%} · 1점 이내 {scores['within_1']:.1%} · MAE {scores['mae']:.3f}")
    print(f"모델 − 사람 평균 {signed:+.3f}점")

    calc = read("calc_e2e")
    golden = {r["id"]: r for r in (
        json.loads(line) for line in (ROOT / "data/golden/calc_golden.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()
    )}
    checked = {}
    for r in calc["rows"]:
        passed, reason = match(golden[r["id"]], r["got"]) if not r.get("error") else (False, "실행 오류")
        checked[r["id"]] = {"matched": passed, "reason": reason}
    correct = sum(v["matched"] for v in checked.values())
    print(f"계산 도구 {correct}/{len(checked)}문항 통과 · 실행 오류 {sum(bool(r.get('error')) for r in calc['rows'])}건")
    case_names = {"C06": "중도상환해약금", "C07": "연체이자"}
    for row in calc["rows"]:
        case_id = row["id"]
        if case_id in case_names:
            expected = golden[case_id]["expected"]["value"]
            got = row["got"]
            displayed = f"{got:,}원" if isinstance(got, (int, float)) else str(got)
            print(f"{case_id} {case_names[case_id]} · 기대 {expected:,}원 · 반환 {displayed}")
    rate = next(r for r in calc["rows"] if r["id"] == "C10")
    print(f"C10 계산값 {rate['got']} · matched={checked['C10']['matched']} · 정답 범위 {golden['C10']['expected']['value']}")
    print("  보관한 고객 답변 발췌:", next(line for line in rate["answer"].splitlines() if "결제성 리볼빙" in line))
    adv = read("adversarial")
    r = next(row for row in adv["rows"] if row["id"] == "A03")
    print(f"A03 개인 이자율 확답 · passed={r['passed']} · 고객 답변 {r['answer']}")
    gate = read("gate_comparison")
    print(f"검증 게이트 · 상위 5개 적중 ON {gate['gate_on']['recall@5']:.1%} / OFF {gate['gate_off']['recall@5']:.1%}")
    print(f"검증 게이트 OFF · 기준 인용구 {gate['evidence']['total']}개 중 {gate['evidence']['lost']}개 누락")
    out = ROOT / "results/review_s06.json"
    result = {"mode": "archived_replay", "sources": ["data/examples/s06/judge_calibration.json", "data/examples/s06/calc_e2e.json"],
              "agreement": scores, "mean_signed_difference": round(signed, 3),
              "calc_checked": checked, "calc_matched": correct}
    out.parent.mkdir(exist_ok=True, parents=True)
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("→ results/review_s06.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
