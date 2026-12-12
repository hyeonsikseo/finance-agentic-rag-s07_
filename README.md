# 약관 답변을 API로 전달하기

같은 고객 질문을 한 번은 답변 전체로, 한 번은 짧은 조각으로 전달합니다. 수업에서는 두 파일을 편집합니다. 이전 회차의 집계와 채점 함수를 포함한 코드는 완성 상태입니다.

[수업 발표자료 PDF](강의자료.pdf)에서 명령, 약관 발췌와 실행 결과를 볼 수 있습니다.

## 시작

강사가 제공한 Git 링크에서 이 회차 코드를 받아 저장소 최상단에서 시작하세요. macOS와 Linux에서 처음 준비할 때는 Python 3.12와 uv를 설치한 뒤 `make setup`을 실행합니다. PowerShell에서는 다음 두 줄을 실행합니다.

```powershell
uv venv --python 3.12 .venv
uv pip install --python .\.venv\Scripts\python.exe -r requirements.txt
```

패키지 설치 후 아래 수업 명령은 인터넷, 모델 API 키, Docker 없이 동작합니다. 일반 응답과 스트림은 실제 FastAPI 요청 처리 코드를 통과합니다. 질문에 답하는 그래프에는 수업용 약관 두 판본의 발췌와 고정된 답을 넣습니다. 모델·검색 성능 측정용으로 쓸 때는 실제 그래프와 인덱스가 필요합니다.

| 순서 | macOS · Linux | Windows PowerShell |
|---|---|---|
| 전체 시작 상태 확인 | `make test` | `.\.venv\Scripts\python.exe -m pytest -q` |
| 오늘의 API 테스트 12개 | `make test-api` | `.\.venv\Scripts\python.exe -m pytest -q tests/test_api.py --tb=line` |
| 실습 1 후 두 기준일의 응답·감사 기록 | `make demo-ask` | `.\.venv\Scripts\python.exe scripts/classroom_demo.py ask` |
| 서비스 상태·인증·입력 형식 | `make demo-ops` | `.\.venv\Scripts\python.exe scripts/classroom_demo.py ops` |
| 실습 2 후 스트리밍 이벤트 | `make demo-stream` | `.\.venv\Scripts\python.exe scripts/classroom_demo.py stream` |

1. [일반 응답](src/finrag/api/main.py)의 `ask`에서 123행과 129행을 채우세요. 질문과 기준일로 그래프를 호출해 얻은 근거를 응답의 `sources`로 변환합니다. 저장한 뒤 `make test-api`를 다시 실행합니다.
2. `make demo-ask`에서 두 판본의 통지 기한을 비교하세요. 응답의 `request_id`와 이번 요청의 감사 로그 ID가 같은지 봅니다. 요청 ID는 실행할 때마다 달라집니다. 로컬 감사 원본은 `logs/classroom-audit.jsonl`입니다.
3. [스트림](src/finrag/api/sse.py)의 `stream_graph` 54~56행을 채우세요. 고객에게 전달할 노드의 조각을 골라 노드 시작 알림과 답변 글자를 순서대로 보냅니다. 저장 후 `make test-api`, `make demo-stream` 순서로 확인하세요.

오늘의 API 테스트는 처음에 **2개 통과, 10개 실패**, 첫 실습 후 **7개 통과, 5개 실패**, 둘째 실습 후 **12개 통과**입니다. 이전 회차 원문·청크를 따로 준비하면 전체 테스트의 건너뜀 수는 달라질 수 있습니다.

## 다음 시간에 가져갈 자료

[두 판본의 교육용 사례](data/examples/s07/notice_period.json)에는 질문, 각 판의 근거 문구와 쪽수, 이전 시간에 생성한 청크 파일의 출처가 들어 있습니다. 기준일을 하나 골라 고객 질문, 답변, 근거 문장과 출처, 일반 응답·감사 로그의 같은 요청 ID를 한 장에 모으세요. 실습용 고정 입력을 썼다는 점을 함께 적으세요. 스트림은 별도 요청이며 현재 구현에서 감사 파일은 일반 응답이 작성합니다.

[한 장 양식](docs/templates/readout_1p.md)을 `docs/readout_1p.md`로 복사한 뒤 다섯 항목을 채우세요. `make check-s07`은 API 테스트, 저장된 일반 응답과 감사 기록, 저장된 스트림의 마지막 답변, 한 장 양식의 작성 상태를 확인합니다. Windows 명령은 `.\.venv\Scripts\python.exe scripts/check_session.py 07`입니다. 발표 내용의 타당성은 수업에서 원문과 대조합니다.

## 선택 복습

지난 시간의 검색 점수와 비용을 다시 볼 때는 [평가 노트북](notebooks/s06_eval.ipynb)을 엽니다. macOS·Linux는 `make notebook`, PowerShell은 `.\.venv\Scripts\python.exe -m jupyter lab notebooks/s06_eval.ipynb`입니다. 이번 실습 및 다음 시간 발표는 노트북을 열지 않고 진행할 수 있습니다.

실제 서비스 구성은 [Compose](docker-compose.yml)에서 확인합니다. `docker compose config --services`는 필요한 서비스 이름을 확인합니다. 컨테이너로 실검색까지 하려면 모델, 검색 인덱스 및 데이터 준비가 추가로 필요합니다. 수업 명령은 호스트의 포트를 열지 않고 TestClient에서 동작합니다.
