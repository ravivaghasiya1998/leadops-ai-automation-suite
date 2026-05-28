import unittest

from data.seed import get_seed_leads
from services.service import hash_password, qualify_lead, verify_password


class ScoringTests(unittest.TestCase):
    def test_high_intent_enterprise_lead_scores_hot(self):
        lead = get_seed_leads()[0]
        lead["budget_band"] = "high"
        lead["requested_demo"] = True
        lead["engagement_score"] = 95

        result = qualify_lead(lead)

        self.assertGreaterEqual(result["score"], 80)
        self.assertEqual(result["tier"], "hot")

    def test_low_budget_lead_goes_to_nurture(self):
        lead = get_seed_leads()[3]
        result = qualify_lead(lead)

        self.assertLess(result["score"], 65)
        self.assertEqual(result["tier"], "nurture")

    def test_password_hashing_roundtrip(self):
        digest = hash_password("DemoPass123!")
        self.assertTrue(verify_password("DemoPass123!", digest))
        self.assertFalse(verify_password("wrong-password", digest))


if __name__ == "__main__":
    unittest.main()
