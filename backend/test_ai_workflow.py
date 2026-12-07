import json
import os
import asyncio
from io import BytesIO
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from fastapi import HTTPException
from fastapi import UploadFile
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import database
import main
import rag_service


class AIWorkflowTests(unittest.TestCase):
    def setUp(self):
        self.engine = create_engine(
            "sqlite://",
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )
        database.Base.metadata.create_all(self.engine)
        self.session_factory = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
        self.db = self.session_factory()
        self.admin = database.DBUser(email="admin@example.test", password_hash="", role="admin", tenant_id="tenant-a")
        self.platform_admin = database.DBUser(email="root@example.test", password_hash="", role="admin", tenant_id="tenant-root", is_platform_admin=True)
        self.support = database.DBUser(email="support@example.test", password_hash="", role="support", tenant_id="tenant-a")
        self.support_peer = database.DBUser(email="peer@example.test", password_hash="", role="support", tenant_id="tenant-a")
        self.outsider = database.DBUser(email="outsider@example.test", password_hash="", role="support", tenant_id="tenant-b")
        self.customer_user = database.DBUser(email="customer@example.test", password_hash="", role="customer", tenant_id="tenant-a")
        self.auth_user = database.DBUser(
            email=database.ADMIN_EMAIL,
            password_hash=database.pwd_context.hash("secure-password"),
            role="admin",
            tenant_id="tenant-a",
        )
        self.db.add_all([self.admin, self.platform_admin, self.support, self.support_peer, self.outsider, self.customer_user, self.auth_user])
        self.db.flush()
        self.customer = database.DBCustomer(
            customer_id="C-101",
            tenure=3,
            monthly_charges=90,
            total_charges=270,
            contract="Month-to-month",
            internet_service="Fiber",
            payment_method="Card",
            paperless_billing="Yes",
            churn_probability=0.82,
            prediction=1,
            risk_level="HIGH",
            tenant_id="tenant-a",
            extra_data=json.dumps({
                "support_ticket": "Billing outage reported",
                "purchase_history": "Premium router",
            }),
        )
        self.db.add(self.customer)
        self.db.commit()

    def tearDown(self):
        self.db.close()
        self.engine.dispose()

    def ask(self, question, user=None):
        return main.ask_customer_ai(
            "C-101",
            main.AIQuestion(question=question),
            self.db,
            user or self.support,
        )

    def test_support_retrieves_support_evidence_not_purchase_history(self):
        support_answer = self.ask("What billing issue did the customer report?")
        self.assertTrue(any("Billing outage reported" in item for item in support_answer["answer"]["evidence"]))
        purchase_answer = self.ask("What product was purchased?")
        self.assertEqual(purchase_answer["answer"]["evidence"], [])
        self.assertNotIn("Premium router", json.dumps(purchase_answer["answer"]))

    def test_cache_is_user_tenant_and_data_scoped(self):
        first_question = "Why is customer C-101 likely to churn?"
        paraphrase = "What are the reasons customer C-101 may leave?"
        self.assertFalse(self.ask(first_question)["cache_hit"])
        self.assertTrue(self.ask(paraphrase)["cache_hit"])
        self.assertFalse(self.ask(first_question, self.support_peer)["cache_hit"])
        with self.assertRaises(HTTPException) as raised:
            self.ask(first_question, self.outsider)
        self.assertEqual(raised.exception.status_code, 404)

    def test_customer_role_can_see_only_its_own_workspace(self):
        self.assertEqual(main.customer_data_user(self.customer_user).id, self.customer_user.id)
        other_tenant_customer = database.DBCustomer(
            customer_id="C-101",
            tenure=12,
            monthly_charges=50,
            total_charges=600,
            contract="Annual",
            churn_probability=0.1,
            prediction=0,
            risk_level="LOW",
            tenant_id="tenant-b",
            extra_data="{}",
        )
        self.db.add(other_tenant_customer)
        self.db.commit()
        customers = main.list_customers(None, None, self.db, self.customer_user)
        self.assertEqual([item["customer_id"] for item in customers], ["C-101"])
        self.assertEqual(main.dashboard_summary(self.db, self.customer_user)["total_customers"], 1)

    def test_platform_admin_sees_customer_emails_and_tasks_across_tenants(self):
        customer = database.DBUser(email="new-tenant@example.test", password_hash="", role="customer", tenant_id="tenant-b")
        self.db.add(customer)
        self.db.flush()
        self.db.add(database.DBAuditLog(
            email=customer.email,
            role=customer.role,
            event="DATASET_UPLOADED",
            method="POST",
            path="/api/customers/upload",
            status_code=200,
            tenant_id=customer.tenant_id,
            details="Imported and scored 4 customer rows",
        ))
        self.db.add(database.DBAIRequest(
            tenant_id=customer.tenant_id,
            user_id=customer.id,
            user_role="CUSTOMER",
            customer_id="C-200",
            question="Explain this customer’s risk",
            question_vector="{}",
            data_fingerprint="fingerprint",
            response="{}",
            source_ids="[]",
            status="success",
            latency_ms=20,
        ))
        self.db.commit()

        access_events = main.list_audit_logs(100, self.db, self.platform_admin)
        ai_events = main.ai_audit_logs(100, self.db, self.platform_admin)
        all_users = main.list_workspace_users(self.db, self.platform_admin)
        workspace_events = main.list_audit_logs(100, self.db, self.admin)

        self.assertTrue(any(event["email"] == customer.email and event["path"] == "/api/customers/upload" for event in access_events))
        self.assertTrue(any(event["details"] == "Imported and scored 4 customer rows" for event in access_events))
        self.assertTrue(any(event["email"] == customer.email and event["question"] == "Explain this customer’s risk" for event in ai_events))
        self.assertFalse(any(event["event"] == "ACCESS" for event in access_events))
        self.assertIn(customer.email, [account["email"] for account in all_users])
        self.assertFalse(any(event["email"] == customer.email for event in workspace_events))

    def test_admin_clear_history_respects_platform_and_workspace_scope(self):
        self.ask("Summarize this workspace record.")
        foreign_request = database.DBAIRequest(
            tenant_id="tenant-b",
            user_id=self.outsider.id,
            user_role="SUPPORT",
            customer_id="C-200",
            question="Foreign workspace result",
            question_vector="{}",
            data_fingerprint="foreign",
            response="{}",
            source_ids="[]",
            status="success",
            latency_ms=10,
        )
        self.db.add(foreign_request)
        self.db.add(database.DBAuditLog(
            email=self.support.email,
            role=self.support.role,
            event="DATASET_UPLOADED",
            tenant_id=self.support.tenant_id,
        ))
        self.db.commit()

        workspace_clear = main.clear_audit_logs(self.db, self.admin)
        self.assertEqual(workspace_clear["deleted_ai_history"], 1)
        self.assertEqual(self.db.query(database.DBAIRequest).filter_by(tenant_id="tenant-b").count(), 1)

        platform_clear = main.clear_audit_logs(self.db, self.platform_admin)
        self.assertEqual(platform_clear["deleted_ai_history"], 1)
        self.assertEqual(self.db.query(database.DBAIRequest).count(), 0)
        self.assertEqual(self.db.query(database.DBAuditLog).count(), 0)

    def test_customer_ai_history_is_private_and_clear_is_per_user(self):
        self.ask("Summarize my customer records.", self.customer_user)
        self.ask("What risks are recorded?", self.support_peer)
        own_history = main.customer_ai_history(100, self.db, self.customer_user)
        peer_history = main.customer_ai_history(100, self.db, self.support_peer)
        self.assertEqual(len(own_history), 1)
        self.assertEqual(own_history[0]["question"], "Summarize my customer records.")
        self.assertTrue(own_history[0]["answer"]["explanation"])
        self.assertEqual(main.customer_ai_history(100, self.db, self.customer_user, customer_id="C-101")[0]["customer_id"], "C-101")
        self.assertEqual(len(peer_history), 1)

        cleared = main.clear_customer_ai_history(self.db, self.customer_user)
        self.assertEqual(cleared["deleted"], 1)
        self.assertEqual(main.customer_ai_history(100, self.db, self.customer_user), [])
        self.assertEqual(len(main.customer_ai_history(100, self.db, self.support_peer)), 1)

    def test_customer_can_upload_and_analyze_its_own_dataset(self):
        csv_data = (
            "customer_id,tenure,monthly_charges,total_charges,contract,support_ticket,purchase_history\n"
            "SELF-1,2,90,180,Month-to-month,Billing issue reported,Premium router\n"
        )
        upload = UploadFile(filename="customers.csv", file=BytesIO(csv_data.encode("utf-8")))
        result = asyncio.run(main.upload_customers(upload, self.db, self.customer_user))
        self.assertEqual(result["imported"], 1)
        upload_log = self.db.query(database.DBAuditLog).filter_by(
            email=self.customer_user.email,
            event="DATASET_UPLOADED",
        ).one()
        self.assertEqual(upload_log.details, "Imported and scored 1 customer rows")
        customer = self.db.query(database.DBCustomer).filter_by(customer_id="SELF-1", tenant_id="tenant-a").one()
        self.assertIn("Billing issue reported", json.dumps(main.ask_customer_ai(
            "SELF-1",
            main.AIQuestion(question="What support issue was reported?"),
            self.db,
            self.customer_user,
        )["answer"]["evidence"]))

        other_tenant = database.DBCustomer(
            customer_id="SELF-1",
            tenure=12,
            monthly_charges=50,
            total_charges=600,
            contract="Annual",
            churn_probability=0.1,
            prediction=0,
            risk_level="LOW",
            tenant_id="tenant-b",
            extra_data="{}",
        )
        self.db.add(other_tenant)
        self.db.commit()
        self.assertEqual(self.db.query(database.DBCustomer).filter_by(customer_id="SELF-1").count(), 2)

    def test_metrics_and_audit_are_tenant_scoped(self):
        self.ask("Summarize the available customer evidence.")
        metrics = main.ai_metrics(self.db, self.support)
        self.assertEqual(metrics["total_requests"], 1)
        self.assertEqual(metrics["cache_hit_rate"], 0)
        self.assertEqual(len(main.ai_audit_logs(100, self.db, self.admin)), 1)

    def test_admin_can_provision_workspace_roles(self):
        account = main.provision_workspace_user(
            main.ProvisionUserInput(email="analyst@example.test", password="securepass123", role="analyst"),
            self.db,
            self.admin,
        )
        self.assertEqual(account["role"], "analyst")
        users = main.list_workspace_users(self.db, self.admin)
        self.assertIn(account, users)
        self.assertNotIn("outsider@example.test", [user["email"] for user in users])

    def test_login_issues_signed_expiring_tokens(self):
        result = main.login_user(
            main.LoginRequest(email=self.auth_user.email, password="secure-password", role="admin"),
            self.db,
        )
        self.assertEqual(main.current_user("Bearer " + result["token"], self.db).id, self.auth_user.id)
        with self.assertRaises(HTTPException) as raised:
            main.current_user("Bearer " + result["token"][:-1] + "x", self.db)
        self.assertEqual(raised.exception.status_code, 401)

    def test_only_platform_admin_identity_can_use_admin_login(self):
        with self.assertRaises(HTTPException) as non_admin:
            main.login_user(
                main.LoginRequest(email=self.admin.email, password="secure-password", role="admin"),
                self.db,
            )
        self.assertEqual(non_admin.exception.status_code, 401)

        with self.assertRaises(HTTPException) as customer_role:
            main.login_user(
                main.LoginRequest(email=database.ADMIN_EMAIL, password="secure-password", role="customer"),
                self.db,
            )
        self.assertEqual(customer_role.exception.status_code, 401)

    def test_workspace_cannot_provision_another_admin(self):
        with self.assertRaises(HTTPException) as raised:
            main.provision_workspace_user(
                main.ProvisionUserInput(email="another-admin@example.test", password="secure-password", role="admin"),
                self.db,
                self.admin,
            )
        self.assertEqual(raised.exception.status_code, 400)
        self.assertIsNone(self.db.query(database.DBUser).filter_by(email="another-admin@example.test").first())

    def test_first_login_creates_only_customer_accounts(self):
        result = main.login_user(
            main.LoginRequest(email="new.user@example.test", password="secure-password"),
            self.db,
        )
        self.assertTrue(result["account_created"])
        self.assertEqual(result["role"], "customer")
        account = self.db.query(database.DBUser).filter_by(email="new.user@example.test").one()
        self.assertNotEqual(account.tenant_id, self.support.tenant_id)
        repeat = main.login_user(
            main.LoginRequest(email="new.user@example.test", password="secure-password"),
            self.db,
        )
        self.assertFalse(repeat["account_created"])
        with self.assertRaises(HTTPException) as invalid_email:
            main.login_user(main.LoginRequest(email="not-an-email", password="secure-password"), self.db)
        self.assertEqual(invalid_email.exception.status_code, 400)
        with self.assertRaises(HTTPException) as role_escalation:
            main.login_user(
                main.LoginRequest(email="new.admin@example.test", password="secure-password", role="admin"),
                self.db,
            )
        self.assertEqual(role_escalation.exception.status_code, 401)
        self.assertIsNone(self.db.query(database.DBUser).filter_by(email="new.admin@example.test").first())

    def test_llm_cannot_replace_customer_facts_with_generated_claims(self):
        class ProviderResponse:
            def __enter__(self):
                return self

            def __exit__(self, *args):
                return None

            def read(self):
                return json.dumps({"choices": [{"message": {"content": json.dumps({
                    "explanation": "Invented customer history",
                    "possible_reason": "Invented churn cause",
                    "suggested_actions": ["Offer a follow-up call"],
                })}}]}).encode("utf-8")

        documents = [{"id": "doc-1", "content": "Contract: month-to-month", "source": "profile.contract"}]
        with patch.dict(os.environ, {"OPENAI_API_KEY": "test-key"}):
            with patch.object(rag_service.urllib.request, "urlopen", return_value=ProviderResponse()):
                answer, called, _ = rag_service.generate_response(
                    "Why is churn risk high?",
                    SimpleNamespace(risk_level="HIGH", churn_probability=0.82),
                    documents,
                )
        self.assertTrue(called)
        self.assertNotIn("Invented", answer["explanation"])
        self.assertNotIn("Invented", answer["possible_reason"])
        self.assertEqual(answer["suggested_actions"], ["Offer a follow-up call"])

    def test_random_forest_prediction_contract_is_unchanged(self):
        os.environ.pop("OPENAI_API_KEY", None)
        prediction = main.score_customer({
            "customer_id": "baseline",
            "tenure": 12,
            "monthly_charges": 70.0,
            "total_charges": 840.0,
            "contract": "Month-to-month",
        })
        self.assertEqual(prediction["risk_level"], "LOW")
        self.assertAlmostEqual(prediction["churn_probability"], 0.1433, places=4)


if __name__ == "__main__":
    unittest.main()