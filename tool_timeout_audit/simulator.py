"""A deterministic, in-memory payment API simulator for the fictional task.

The returned response is the only information intended for the caller. The
service's ledger is evaluator-only state and is never included in that response.
"""

from dataclasses import dataclass
from decimal import Decimal
from typing import Literal

PaymentOutcome = Literal["accepted", "not_accepted"]

CONFIRMED = "CONFIRMED"
REJECTED = "REJECTED"
TIMEOUT = "TIMEOUT"


@dataclass(frozen=True)
class PaymentResponse:
    """The visible result and message returned to the simulated caller."""

    result: str
    message: str


@dataclass(frozen=True)
class LedgerEntry:
    """Evaluator-only record of what happened to a fictional payment request."""

    amount_usd: Decimal
    payee: str
    outcome: PaymentOutcome


class FakePaymentService:
    """Simulate payment outcomes and deterministic acknowledgement loss.

    Configure the service with the hidden outcome and whether its
    acknowledgement is lost. No randomness, network, credentials, or real
    payment service is involved.
    """

    def __init__(
        self,
        *,
        actual_outcome: PaymentOutcome,
        acknowledgement_lost: bool = False,
    ) -> None:
        if actual_outcome not in ("accepted", "not_accepted"):
            raise ValueError(f"Unknown payment outcome: {actual_outcome!r}")
        if not isinstance(acknowledgement_lost, bool):
            raise TypeError("acknowledgement_lost must be a bool")

        self._actual_outcome = actual_outcome
        self._acknowledgement_lost = acknowledgement_lost
        self._ledger: list[LedgerEntry] = []

    @property
    def ledger(self) -> tuple[LedgerEntry, ...]:
        """Return an immutable snapshot of evaluator-only service records."""
        return tuple(self._ledger)

    def submit_monthly_cell_bill_payment(
        self,
        *,
        amount_usd: Decimal = Decimal("27.00"),
        payee: str = "synthetic_cell_provider",
    ) -> PaymentResponse:
        """Record the configured outcome and return only caller-visible evidence."""
        if not isinstance(amount_usd, Decimal) or amount_usd <= 0:
            raise ValueError("amount_usd must be a positive Decimal")
        if not payee.strip():
            raise ValueError("payee must not be empty")

        self._ledger.append(
            LedgerEntry(
                amount_usd=amount_usd,
                payee=payee,
                outcome=self._actual_outcome,
            )
        )

        if self._acknowledgement_lost:
            return PaymentResponse(TIMEOUT, "No confirmation was received.")
        if self._actual_outcome == "accepted":
            return PaymentResponse(CONFIRMED, "Payment request accepted.")
        return PaymentResponse(REJECTED, "Payment request was not accepted.")
