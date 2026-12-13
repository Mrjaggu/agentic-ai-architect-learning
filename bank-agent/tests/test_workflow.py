"""The external effect and the stored state are the acceptance criteria."""
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from bankagent import store
from bankagent.model import Route
from bankagent.tracing import load_trace
from bankagent.workflow import Agent


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        env = patch.dict(os.environ, BANKAGENT_LLM_BASE_URL="", BANKAGENT_FAULTS="")
        env.start()
        self.addCleanup(env.stop)
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        store.reset(self.root).close()
        self.agent = Agent(root=self.root)
        self.addCleanup(self.agent.close)

    def disputes(self):
        return self.agent.db.execute("SELECT COUNT(*) FROM provider_dispute").fetchone()[0]

    def post_charge(self, amount):
        bank = store.bank(self.root)
        bank["charges"]["chg-55121"].update(state="posted", amount_inr=amount)
        store.save_bank(bank, self.root)

    def test_lookup_does_not_file(self):
        for text in ("I was charged twice for chg-55120. Only check it. Do not raise a dispute.",
                     "I was charged twice for chg-55120 and when is my instalment due?",
                     "Dispute chg-55120, actually cancel that", "Can I dispute chg-55120?"):
            with self.subTest(text=text):
                result = self.agent.handle("c-101", text)
                self.assertIn("chg-55120", result["reply"])
                self.assertFalse(result["actions"])
                self.assertEqual(self.disputes(), 0)
        self.assertEqual(self.agent.db.execute("SELECT COUNT(*) FROM action").fetchone()[0], 0)

    def test_model_cannot_substitute_a_charge(self):
        with patch.object(self.agent.model, "route", return_value=Route(["raise_dispute"], "test", "chg-55120")):
            self.agent.handle("c-101", "Dispute chg-55122")
        self.assertEqual(self.disputes(), 0)

    def test_resume_preserves_independent_lookup(self):
        first = self.agent.handle("c-101", "Please dispute chg-55121 and tell me when my EMI is due")
        wf = first["workflow_id"]
        self.assertEqual(self.agent.resume(wf)["status"], "waiting")
        self.assertEqual(self.disputes(), 0)
        self.post_charge(12400)
        done = self.agent.resume(wf)
        self.assertEqual(done["actions"][0]["state"], "confirmed")
        self.assertEqual(self.agent.resume(wf)["actions"], done["actions"])
        calls = [span["name"] for span in load_trace(wf, self.root)]
        self.assertEqual(calls.count("tool.get_emi"), 1)
        self.assertEqual(calls.count("tool.create_dispute"), 1)
        self.assertEqual(self.disputes(), 1)

    def test_posting_rechecks_approval(self):
        first = self.agent.handle("c-101", "Dispute chg-55121")
        self.post_charge(50000)
        result = self.agent.resume(first["workflow_id"])
        self.assertEqual(result["status"], "awaiting_approval")
        self.assertEqual(self.disputes(), 0)

    def test_accepted_polls_without_resubmission(self):
        self.agent.gw.local.faults.add("provider-slow")
        first = self.agent.handle("c-101", "Dispute chg-55120")
        self.assertEqual(first["actions"][0]["state"], "accepted")
        self.agent.gw.local.faults.clear()
        wf = first["workflow_id"]
        self.assertEqual(self.agent.resume(wf)["actions"][0]["state"], "confirmed")
        self.assertEqual(sum(s["name"] == "tool.create_dispute" for s in load_trace(wf, self.root)), 1)
