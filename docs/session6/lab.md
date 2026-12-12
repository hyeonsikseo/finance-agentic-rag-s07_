# 검색·답변 지표와 일치도 실습

## 실습 1 · 검색 기록 집계

1. `src/finrag/eval/metrics.py`의 `aggregate`를 작성합니다. `rows`의 한 행은 문항 하나입니다. 첫 정답 순위의 역수와 상위 k개 적중을 전체와 유형별로 평균 냅니다.
2. 답변 여부가 기록된 행에서는 답변률을 냅니다. 답할 수 있는 문항과 답할 값이 없는 문항은 분모를 나누어 오거절률과 미답변 정확도를 냅니다.
3. `make test` 후 `make compare`를 실행합니다. 연습용 모델 실행에서 실제 모델의 답변 품질과 미측정 토큰 사용량은 `-`입니다. 검색과 걸린 시간은 기록된 값입니다.

## 실습 2 · 사람과 모델의 점수 차이

1. `src/finrag/eval/judge.py`의 `agreement`를 작성합니다. 두 점수 목록을 같은 위치에서 짝짓습니다. 쌍의 수, 완전 일치율, 1점 이내 비율, 평균 절대오차를 반환합니다. 빈 입력이면 `{"n": 0}`입니다.
2. `make test` 후 `make review-s06`을 실행합니다. 보관한 점수 17쌍에 방금 작성한 함수를 적용합니다. 이어서 기존 15개 계산 반환값을 현재 정답표와 다시 맞춰 보고 C10의 실제 답변도 읽습니다.
3. `make filter-accuracy`는 세 입력 중 agentic의 문서 조건을 확인합니다. `make roi-example`은 별도의 실제 토큰 기록으로 월 비용을 계산합니다. 자신의 실시간 결과가 있고 토큰 사용량이 기록된 경우 `make roi`도 사용할 수 있습니다.

| 작업 | macOS | Windows PowerShell |
|---|---|---|
| 전체 테스트 | `make test` | `.\.venv\Scripts\python.exe -m pytest -q` |
| 결과 세 파일 비교 | `make compare` | `.\.venv\Scripts\python.exe -c "import sys; sys.path.insert(0,'src'); from finrag.eval import report; sys.exit(report.main())"` |
| 보관 결과 재검토 | `make review-s06` | `.\.venv\Scripts\python.exe scripts/review_s06.py` |
| 필터 비교 | `make filter-accuracy` | `.\.venv\Scripts\python.exe scripts/filter_accuracy.py` |
| 실모델 비용 예시 | `make roi-example` | `.\.venv\Scripts\python.exe scripts/roi.py --example` |
| 하루 2,000건 가정 | `make roi-example DAILY=2000` | `.\.venv\Scripts\python.exe scripts/roi.py --example --daily 2000` |
| 내 agentic 비용 | `make roi` | `.\.venv\Scripts\python.exe scripts/roi.py` |
| 제출 확인 | `make check-s06` | `.\.venv\Scripts\python.exe scripts/check_session.py 06` |

`make judge`, `make judge-calibrate`, `make calc-e2e`는 그래프나 모델을 새로 실행하는 추가 명령입니다. 수업 중 짧은 검증과 사전 실행 예시를 구분합니다.
