# 평가와 비용 한 장

수업 후 `docs/templates/roi.md`를 `docs/roi.md`로 복사해 채웁니다. 같은 40문항 결과에서 발견한 사실 한 가지, C10의 계산 검사와 고객 답변 차이 한 가지, 비용 추정의 가정 한 가지를 적습니다. 자기 질문에서 바뀐 검색 순위나 답변을 검토했다면 해당 문항과 파일을 표시합니다.

1. 두 함수를 완성하고 `make test`, `make compare`, `make review-s06`을 실행합니다. 재검토 출력은 본인이 작성한 일치도 함수의 계산과 보관 반환값의 재채점 결과입니다.
2. `make roi-example`로 토큰 기록을 계산합니다. 다른 규모를 대조하려면 `make roi-example DAILY=2000`을 실행합니다. 두 명령이 같은 `results/roi_example.json`을 쓰므로 문서에 어느 규모의 표인지 표시합니다.
3. `make check-s06`을 실행해 `results/check_s06.json`의 다섯 항목을 확인합니다. 수업 경로에서는 새 API 호출이 필요하지 않습니다.

[명령과 Windows 대체 명령](lab.md)
