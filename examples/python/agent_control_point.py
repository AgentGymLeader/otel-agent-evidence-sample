#!/usr/bin/env python3
"""Emit a minimal runtime signal and an external evidence placeholder.

The point of the sample is the correlation boundary, not the detector itself.
No prompts, tool arguments, customer data, or private repository content are
written into the runtime telemetry event.
"""

from __future__ import annotations

import argparse
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


RUNTIME_LOG = "agent-threat-detection-log.jsonl"
EVIDENCE_LOG = "external-evidence-placeholder.jsonl"


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def new_correlation_id() -> str:
    return f"corr_{uuid.uuid4().hex}"


def build_runtime_event(correlation_id: str) -> dict[str, Any]:
    return {
        "time_unix_nano": 0,
        "observed_time": utc_now(),
        "severity_text": "WARN",
        "name": "agent.threat.detection",
        "body": "Agent control point requested human review.",
        "attributes": {
            "agent.name": "example-agent",
            "agent.threat.detection.action": "review_required",
            "agent.threat.detection.correlation_id": correlation_id,
            "agent.threat.detection.rule_id": "tool.write.sensitive_path",
            "agent.threat.detection.ruleset": "sample-local-controls",
            "agent.threat.detection.severity": "medium",
        },
    }


def build_external_evidence_placeholder(correlation_id: str) -> dict[str, Any]:
    return {
        "created_at": utc_now(),
        "correlation_id": correlation_id,
        "record_type": "external_evidence_placeholder",
        "producer": "example-agent",
        "summary": "A write-like action touched a path that requires review.",
        "payload_redacted": True,
        "format_note": (
            "This sample intentionally does not define an external evidence "
            "envelope or compliance packet format."
        ),
    }


def append_jsonl(path: Path, record: dict[str, Any]) -> None:
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, sort_keys=True) + "\n")


def run(out_dir: Path) -> tuple[Path, Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    correlation_id = new_correlation_id()

    runtime_path = out_dir / RUNTIME_LOG
    evidence_path = out_dir / EVIDENCE_LOG

    append_jsonl(runtime_path, build_runtime_event(correlation_id))
    append_jsonl(evidence_path, build_external_evidence_placeholder(correlation_id))

    return runtime_path, evidence_path


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="sample-output", help="output directory")
    args = parser.parse_args()

    runtime_path, evidence_path = run(Path(args.out))
    print(f"wrote {runtime_path}")
    print(f"wrote {evidence_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
