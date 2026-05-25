#!/usr/bin/env python3
"""Run all script-level self-tests for this standalone NexaForgeLab skill repository."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def run() -> dict:
    scripts = sorted((ROOT / "scripts").glob("*.py"))
    results = []
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
    for script in scripts:
        started = time.time()
        proc = subprocess.run(
            [sys.executable, "-B", str(script), "--self-test"],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            timeout=45,
            env=env,
        )
        passed = proc.returncode == 0
        detail = (proc.stdout or proc.stderr).strip()[:2000]
        try:
            payload = json.loads(proc.stdout)
            passed = passed and bool(payload.get("passed", True))
            detail = json.dumps(payload, ensure_ascii=False)[:2000]
        except Exception:
            pass
        results.append({
            "script": script.name,
            "passed": passed,
            "duration_ms": round((time.time() - started) * 1000),
            "detail": detail,
        })
    return {
        "brand": "NexaForgeLab",
        "homepage": "https://www.deeplab.im/",
        "skill": ROOT.name,
        "script_count": len(scripts),
        "passed": all(item["passed"] for item in results),
        "results": results,
    }


def main() -> int:
    result = run()
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
