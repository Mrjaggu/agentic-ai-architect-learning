"""Acceptance tests: each milestone's observable result must hold. Run: python -m unittest -v"""
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


class MilestoneTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.home = tempfile.mkdtemp(prefix="bankagent-test-")
        os.environ["BANKAGENT_HOME"] = cls.home
        os.environ.pop("BANKAGENT_LLM_BASE_URL", None)  # tests always use the deterministic model

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.home, ignore_errors=True)

    def _milestone(self, n):
        from bankagent.milestones import run
        out = io.StringIO()
        with redirect_stdout(out):
            code = run(n)
        self.assertEqual(code, 0, out.getvalue())

    def test_m1_workflow_states(self):
        self._milestone(1)

    def test_m2_grounding(self):
        self._milestone(2)

    def test_m3_tools_memory_approval(self):
        self._milestone(3)

    def test_m4_trace_and_break(self):
        self._milestone(4)

    def test_m5_evaluate(self):
        self._milestone(5)

    def test_m6_service(self):
        self._milestone(6)


class UnitTests(unittest.TestCase):
    def test_memory_refuses_authority_it_does_not_have(self):
        from bankagent.memory import Memory
        from bankagent import store
        root = Path(tempfile.mkdtemp())
        mem = Memory(store.reset(root))
        with self.assertRaises(LookupError):
            mem.for_action("c-102", "account_status")
        self.assertEqual(mem.for_action("c-101", "contact_channel")["value"], "email")

    def test_mcp_server_speaks_both_protocol_revisions(self):
        from bankagent.mcp_server import handle
        from bankagent.tools import ToolServer
        os.environ["BANKAGENT_HOME"] = tempfile.mkdtemp()
        srv = ToolServer()
        r = handle(srv, {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-11-25"}})
        self.assertEqual(r["result"]["protocolVersion"], "2025-11-25")
        r = handle(srv, {"jsonrpc": "2.0", "id": 2, "method": "tools/list",
                         "params": {"_meta": {"io.modelcontextprotocol/protocolVersion": "2026-07-28"}}})
        self.assertEqual(r["result"]["resultType"], "complete")
        self.assertIn("create_dispute", [t["name"] for t in r["result"]["tools"]])

    def test_eval_is_deterministic(self):
        from bankagent.evals import run_eval
        a, b = run_eval("v2-fixed"), run_eval("v2-fixed")
        self.assertEqual([r["fails"] for r in a["rows"]], [r["fails"] for r in b["rows"]])


if __name__ == "__main__":
    unittest.main()
