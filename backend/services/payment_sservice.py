"""Simulated payments/refunds. Only ever called AFTER a human approves (see api/approvals.py)."""
import uuid


def pay_bill(payee: str, amount: float) -> str:
    return f"Paid ${amount:.2f} to {payee} (ref {uuid.uuid4().hex[:8]})"


def request_refund(merchant: str, amount: float) -> str:
    return f"Refund request of ${amount:.2f} filed with {merchant} (ref {uuid.uuid4().hex[:8]})"
