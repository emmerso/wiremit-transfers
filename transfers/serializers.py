"""Serializers check incoming JSON and shape outgoing JSON."""
from decimal import Decimal

from rest_framework import serializers

from .models import Customer, Recipient, Transfer

MAX_ID = 2**63 - 1  # largest value a BIGINT column can hold


class CreateTransferSerializer(serializers.Serializer):
    customerId = serializers.IntegerField(min_value=1, max_value=MAX_ID)
    recipientId = serializers.IntegerField(min_value=1, max_value=MAX_ID)
    amount = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        min_value=Decimal("10"),
        max_value=Decimal("1000"),
    )

    def validate(self, data):
        """Checks that need the database. Runs after the field checks pass."""
        if not Customer.objects.filter(id=data["customerId"]).exists():
            raise serializers.ValidationError({"customerId": "Customer does not exist."})

        recipient_is_theirs = Recipient.objects.filter(
            id=data["recipientId"], customer_id=data["customerId"]
        ).exists()
        if not recipient_is_theirs:
            raise serializers.ValidationError(
                {"recipientId": "Recipient does not belong to this customer."}
            )
        return data


class TransferSerializer(serializers.ModelSerializer):
    customerId = serializers.IntegerField(source="customer_id")
    recipientId = serializers.IntegerField(source="recipient_id")
    createdAt = serializers.DateTimeField(source="created_at")

    class Meta:
        model = Transfer
        fields = ["id", "customerId", "recipientId", "amount", "fee", "total", "status", "createdAt"]
