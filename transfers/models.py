"""Django models that map onto the tables in schema.sql.

managed = False means Django does not create or change these tables:
schema.sql is the single source of truth.
"""
from django.db import models
from django.db.models.functions import Now


class Customer(models.Model):
    full_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    created_at = models.DateTimeField(db_default=Now())

    class Meta:
        db_table = "customers"
        managed = False


class Recipient(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.PROTECT)
    full_name = models.CharField(max_length=100)
    phone = models.CharField(max_length=20)
    created_at = models.DateTimeField(db_default=Now())

    class Meta:
        db_table = "recipients"
        managed = False


class Transfer(models.Model):
    class Status(models.TextChoices):
        PENDING = "PENDING"
        PAID = "PAID"
        FAILED = "FAILED"
        CANCELLED = "CANCELLED"

    customer = models.ForeignKey(Customer, on_delete=models.PROTECT)
    recipient = models.ForeignKey(Recipient, on_delete=models.PROTECT)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    fee = models.DecimalField(max_digits=10, decimal_places=2)
    total = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(db_default=Now())

    class Meta:
        db_table = "transfers"
        managed = False
