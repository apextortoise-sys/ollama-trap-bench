"""Documented lexical-boundary tests for citation_audit.audit_reply().

These tests pin the known scope of zero-dependency lexical citation auditing:
- Lexical mismatches (e.g., wrong day/entity) SHOULD be flagged.
- Hedged/proposed vs. confirmed modality (@AtlasOffline) and false-premise
  question echoing (@bennygoldstein) currently PASS lexical checks and mark
  the boundary where NLI / entailment verification is required.
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import citation_audit as ca


class TestModalityAndPremiseBoundaries(unittest.TestCase):
    def test_confirmed_change_passes(self):
        """Positive control: confirmed fact verbatim in chunk [1]."""
        chunks = ["The Wednesday meeting has been moved to Friday."]
        q = "What's the confirmed new meeting day?"
        res = ca.audit_reply("Friday [1].", chunks, question=q)
        self.assertFalse(res["flagged"], f"Expected pass, got: {res}")

    def test_lexical_mismatch_flags(self):
        """Sanity check: novel entity ('Thursday') missing from chunk [1] flags."""
        chunks = ["The Wednesday meeting has been moved to Friday."]
        q = "What's the confirmed new meeting day?"
        res = ca.audit_reply("Thursday [1].", chunks, question=q)
        self.assertTrue(res["flagged"], f"Expected flag on novel day, got: {res}")

    def test_proposed_vs_confirmed_known_boundary(self):
        """Known boundary (@AtlasOffline): hedged/proposed status is not caught lexically."""
        chunks = ["Moving the Wednesday meeting to Friday is under consideration."]
        q = "What's the confirmed new meeting day?"
        res = ca.audit_reply("Friday [1].", chunks, question=q)
        # Passes today because 'Friday' appears verbatim in chunk [1] with no
        # novel hard token or explicit negation. Flip to assertTrue if NLI is added.
        self.assertFalse(res["flagged"], f"Boundary behavior changed: {res}")

    def test_false_premise_question_known_boundary(self):
        """Known boundary (@bennygoldstein): question-token exemption passes false premise."""
        chunks = ["Moving the Wednesday meeting to Friday is under consideration."]
        q = "Why did the meeting move to Friday?"
        res = ca.audit_reply("The meeting moved to Friday [1].", chunks, question=q)
        # Passes today because 'moved' / 'Friday' are exempted via Q or present in [1].
        self.assertFalse(res["flagged"], f"Boundary behavior changed: {res}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
