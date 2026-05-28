import unittest

from sqlalchemy import delete

from data.seed import get_seed_leads
from database import session_scope
from models.model import ActivityItem, Lead, User, UserSession, WorkflowRun
from services.service import (
    create_tables,
    login_user,
    qualify_single_lead,
    register_user,
    run_automation,
    seed_initial_data,
)


class WorkflowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        create_tables()
        seed_initial_data()

    def setUp(self):
        with session_scope() as session:
            session.execute(delete(ActivityItem))
            session.execute(delete(WorkflowRun))
            session.execute(delete(UserSession))
            session.execute(delete(User).where(User.email == "workflow-test@leadops-suite.com"))
            session.execute(delete(Lead))
            for item in get_seed_leads():
                session.add(Lead(**item))

    def test_workflow_processes_selected_leads(self):
        register_user("workflow-test@leadops-suite.com", "Workflow Test", "DemoPass123!")
        auth = login_user("workflow-test@leadops-suite.com", "DemoPass123!")

        class DummyUser:
            id = auth["user"]["id"]

        result = run_automation(user=DummyUser(), lead_ids=["lead-101", "lead-102"])

        self.assertEqual(result["workflow"]["processed_count"], 2)
        self.assertEqual(result["workflow"]["synced_count"], 2)
        self.assertEqual(len(result["processed_leads"]), 2)
        self.assertTrue(all(item["outreach"] for item in result["processed_leads"]))

    def test_single_lead_qualification_persists(self):
        result = qualify_single_lead("lead-101")
        self.assertIn("score", result["lead"]["qualification"])


if __name__ == "__main__":
    unittest.main()
