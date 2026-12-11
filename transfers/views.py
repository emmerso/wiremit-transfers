from django.db import DatabaseError, connection
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .fees import calculate_fee
from .models import Customer, Transfer
from .serializers import CreateTransferSerializer, TransferSerializer


@extend_schema(responses={200: dict, 503: dict})
@api_view(["GET"])
def health(request):
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
    except DatabaseError:
        return Response(
            {"status": "error", "detail": "Database is unreachable."},
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )
    return Response({"status": "ok"})


@extend_schema(request=CreateTransferSerializer, responses={201: TransferSerializer})
@api_view(["POST"])
def create_transfer(request):
    serializer = CreateTransferSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)  # invalid input returns 400
    data = serializer.validated_data

    # The server works out the fee and total. The client cannot send them.
    fee = calculate_fee(data["amount"])
    transfer = Transfer.objects.create(
        customer_id=data["customerId"],
        recipient_id=data["recipientId"],
        amount=data["amount"],
        fee=fee,
        total=data["amount"] + fee,
        status=Transfer.Status.PENDING,
    )
    transfer.refresh_from_db()  # read back created_at, which the database set
    return Response(TransferSerializer(transfer).data, status=status.HTTP_201_CREATED)


@extend_schema(responses=TransferSerializer)
@api_view(["GET"])
def get_transfer(request, transfer_id):
    transfer = get_object_or_404(Transfer, id=transfer_id)
    return Response(TransferSerializer(transfer).data)


@extend_schema(request=None, responses={200: TransferSerializer})
@api_view(["PATCH"])
def cancel_transfer(request, transfer_id):
    # One UPDATE that only matches PENDING rows. If two requests arrive at the
    # same time, only one can change the row, so there is no race condition.
    updated = Transfer.objects.filter(id=transfer_id, status=Transfer.Status.PENDING).update(
        status=Transfer.Status.CANCELLED
    )
    transfer = get_object_or_404(Transfer, id=transfer_id)  # 404 if it never existed
    if not updated:
        return Response(
            {"detail": f"Only PENDING transfers can be cancelled. This one is {transfer.status}."},
            status=status.HTTP_409_CONFLICT,
        )
    return Response(TransferSerializer(transfer).data)


@extend_schema(
    parameters=[OpenApiParameter("status", str, enum=Transfer.Status.values)],
    responses=TransferSerializer(many=True),
)
@api_view(["GET"])
def customer_transfers(request, customer_id):
    customer = get_object_or_404(Customer, id=customer_id)
    transfers = Transfer.objects.filter(customer=customer).order_by("-created_at", "-id")

    status_filter = request.query_params.get("status")
    if status_filter is not None:
        if status_filter not in Transfer.Status.values:
            allowed = ", ".join(Transfer.Status.values)
            return Response(
                {"status": f"Invalid status. Use one of: {allowed}."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        transfers = transfers.filter(status=status_filter)

    return Response(TransferSerializer(transfers, many=True).data)
