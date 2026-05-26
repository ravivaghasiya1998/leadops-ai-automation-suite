import unittest

from data.seed import get_seed_leads
from services.service import qualify_lead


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


if __name__ == "__main__":
    unittest.main()
