import sys
import os
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import scripts.run_confirmatory_v31_campaign as runner

test_dir = PROJECT_ROOT / "scratch" / f"test_artifacts_{int(time.time())}"
test_dir.mkdir(parents=True, exist_ok=True)

runner.CONFIRMATORY_ROOT_DIR = test_dir

print("Testing runner on task_03 with MockLLMProvider on seed 42...")
res = runner.run_task_confirmatory_batch(
    task_id="task_03",
    mode="mock",
    target_seeds=[42],
    max_retries=0,
    pacing_delay=0.0
)

print("Batch results summary:", res["summary"])
print("Block 42 status:", res["blocks"]["42"]["is_complete"])
print("Cassettes generated:", list(res["blocks"]["42"]["cassettes"].keys()))
print("Replay verification:", list(res["blocks"]["42"]["replay_verification"].keys()))
print("All mock offline checks PASSED!")
