import unittest

from data.seed import get_seed_leads
from models.model import Lead
from services.service import leadops_service


class WorkflowTests(unittest.TestCase):
    def test_workflow_processes_selected_leads(self):
        leads = [Lead(**item) for item in get_seed_leads()]
        original_service_leads = leadops_service.leads
        original_runs = leadops_service.workflow_runs
        original_activity = leadops_service.activity

        try:
            leadops_service.leads = leads
            leadops_service.workflow_runs = []
            leadops_service.activity = []
            result = leadops_service.run_automation(lead_ids=["lead-101", "lead-102"])

            self.assertEqual(result["workflow"]["processed_count"], 2)
            self.assertEqual(result["workflow"]["synced_count"], 2)
            self.assertEqual(len(result["processed_leads"]), 2)
            self.assertTrue(all(lead.qualification for lead in leads if lead.id in {"lead-101", "lead-102"}))
        finally:
            leadops_service.leads = original_service_leads
            leadops_service.workflow_runs = original_runs
            leadops_service.activity = original_activity


if __name__ == "__main__":
    unittest.main()
