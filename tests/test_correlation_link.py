from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from examples.python.agent_control_point import EVIDENCE_LOG, RUNTIME_LOG, run


FORBIDDEN_RUNTIME_KEYS = {
    "prompt",
    "tool_arguments",
    "business_payload",
    "customer_data",
    "private_repository_content",
}


def read_first_jsonl(path: Path) -> dict:
    with path.open(encoding="utf-8") as handle:
        return json.loads(handle.readline())


class CorrelationLinkTest(unittest.TestCase):
    def test_runtime_event_links_to_external_evidence_placeholder(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp)
            run(out_dir)

            runtime = read_first_jsonl(out_dir / RUNTIME_LOG)
            evidence = read_first_jsonl(out_dir / EVIDENCE_LOG)

        attributes = runtime["attributes"]
        self.assertEqual(runtime["name"], "agent.threat.detection")
        self.assertIn("agent.threat.detection.correlation_id", attributes)
        self.assertEqual(
            attributes["agent.threat.detection.correlation_id"],
            evidence["correlation_id"],
        )
        self.assertTrue(evidence["payload_redacted"])

    def test_runtime_event_does_not_embed_sensitive_payload_fields(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp)
            run(out_dir)
            runtime = read_first_jsonl(out_dir / RUNTIME_LOG)

        serialized = json.dumps(runtime)
        for key in FORBIDDEN_RUNTIME_KEYS:
            self.assertNotIn(key, serialized)


if __name__ == "__main__":
    unittest.main()
