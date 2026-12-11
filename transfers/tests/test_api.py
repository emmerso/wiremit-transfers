from decimal import Decimal
from unittest.mock import patch

from django.db import OperationalError
from rest_framework.test import APITestCase

from transfers.models import Customer, Recipient, Transfer


class ApiTestCase(APITestCase):
    """Shared test data: two customers, each with one recipient."""

    @classmethod
    def setUpTestData(cls):
        cls.customer = Customer.objects.create(full_name="Test One", email="one@example.com")
        cls.other = Customer.objects.create(full_name="Test Two", email="two@example.com")
        cls.recipient = Recipient.objects.create(
            customer=cls.customer, full_name="Mine", phone="+263000000001"
        )
        cls.other_recipient = Recipient.objects.create(
            customer=cls.other, full_name="Theirs", phone="+263000000002"
        )

    def make_transfer(self, status=Transfer.Status.PENDING):
        return Transfer.objects.create(
            customer=self.customer,
            recipient=self.recipient,
            amount=Decimal("100.00"),
            fee=Decimal("3.00"),
            total=Decimal("103.00"),
            status=status,
        )


class HealthTests(ApiTestCase):
    def test_ok(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})

    def test_database_down(self):
        with patch("transfers.views.connection.cursor", side_effect=OperationalError):
            response = self.client.get("/health")
        self.assertEqual(response.status_code, 503)


class CreateTransferTests(ApiTestCase):
    def post(self, **changes):
        body = {
            "customerId": self.customer.id,
            "recipientId": self.recipient.id,
            "amount": "100.00",
        }
        body.update(changes)
        return self.client.post("/transfers", body, format="json")

    def test_creates_pending_transfer_with_fee_and_total(self):
        response = self.post()
        self.assertEqual(response.status_code, 201)
        data = response.json()
        self.assertEqual(data["fee"], "3.00")
        self.assertEqual(data["total"], "103.00")
        self.assertEqual(data["status"], "PENDING")
        self.assertEqual(Transfer.objects.count(), 1)

    def test_accepts_the_limits(self):
        for amount in ["10", "1000"]:
            with self.subTest(amount=amount):
                self.assertEqual(self.post(amount=amount).status_code, 201)

    def test_rejects_bad_amounts(self):
        for amount in ["9.99", "1000.01", "-50", "abc", "NaN", "10.001", None]:
            with self.subTest(amount=amount):
                response = self.post(amount=amount)
                self.assertEqual(response.status_code, 400)
                self.assertIn("amount", response.json())
        self.assertEqual(Transfer.objects.count(), 0)

    def test_rejects_unknown_customer(self):
        response = self.post(customerId=999999)
        self.assertEqual(response.status_code, 400)
        self.assertIn("customerId", response.json())

    def test_rejects_someone_elses_recipient(self):
        response = self.post(recipientId=self.other_recipient.id)
        self.assertEqual(response.status_code, 400)
        self.assertIn("recipientId", response.json())

    def test_rejects_empty_body(self):
        response = self.client.post("/transfers", {}, format="json")
        self.assertEqual(response.status_code, 400)


class GetTransferTests(ApiTestCase):
    def test_returns_transfer(self):
        transfer = self.make_transfer()
        response = self.client.get(f"/transfers/{transfer.id}")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["id"], transfer.id)

    def test_missing_transfer(self):
        self.assertEqual(self.client.get("/transfers/999999").status_code, 404)


class CancelTransferTests(ApiTestCase):
    def test_cancels_pending(self):
        transfer = self.make_transfer()
        response = self.client.patch(f"/transfers/{transfer.id}/cancel")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "CANCELLED")

    def test_cannot_cancel_if_not_pending(self):
        for state in ["PAID", "FAILED", "CANCELLED"]:
            with self.subTest(state=state):
                transfer = self.make_transfer(status=state)
                response = self.client.patch(f"/transfers/{transfer.id}/cancel")
                self.assertEqual(response.status_code, 409)
                transfer.refresh_from_db()
                self.assertEqual(transfer.status, state)

    def test_missing_transfer(self):
        self.assertEqual(self.client.patch("/transfers/999999/cancel").status_code, 404)


class CustomerTransfersTests(ApiTestCase):
    def test_newest_first_and_filter(self):
        older = self.make_transfer(status="PAID")
        newer = self.make_transfer()
        url = f"/customers/{self.customer.id}/transfers"

        ids = [item["id"] for item in self.client.get(url).json()]
        self.assertEqual(ids, [newer.id, older.id])

        ids = [item["id"] for item in self.client.get(url + "?status=PAID").json()]
        self.assertEqual(ids, [older.id])

    def test_invalid_status(self):
        response = self.client.get(f"/customers/{self.customer.id}/transfers?status=DONE")
        self.assertEqual(response.status_code, 400)

    def test_missing_customer(self):
        self.assertEqual(self.client.get("/customers/999999/transfers").status_code, 404)
