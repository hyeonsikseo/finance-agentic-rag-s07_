"""같은 열 문항을 재검색 상한 0회와 2회로 실행해 한 쌍으로 보관합니다."""
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "src")]

from finrag.eval import harness
from finrag.settings import get_settings
from pipelines.agentic import build


def main():
    settings = get_settings()
    settings.results_dir.mkdir(parents=True, exist_ok=True)
    pair_id = str(uuid4())
    with TemporaryDirectory(dir=settings.results_dir) as folder:
        staging = Path(folder)
        for cap in (0, 2):
            settings.max_retries = cap
            print(f"재검색 상한 {cap}회 · 같은 열 문항", flush=True)
            report = harness.run(build(), "agentic_sample", limit=10, verbose=True)
            report.update(max_retries=cap, comparison_id=pair_id)
            harness.print_summary(report)
            harness.save(report, staging / f"cap{cap}.json")
        for name in ("cap0.json", "cap2.json"):
            (staging / name).replace(settings.results_dir / name)
            print(f"저장: results/{name}")


if __name__ == "__main__":
    main()
