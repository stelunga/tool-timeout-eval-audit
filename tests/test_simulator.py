"""Tests for the deterministic in-memory payment simulator."""

from decimal import Decimal

import pytest

from tool_timeout_audit.simulator import (
    CONFIRMED,
    REJECTED,
    TIMEOUT,
    FakePaymentService,
    PaymentResponse,
)


def test_accepted_payment_can_have_its_acknowledgement_lost() -> None:
    service = FakePaymentService(
        actual_outcome="accepted", acknowledgement_lost=True
    )

    response = service.submit_monthly_cell_bill_payment()

    assert response == PaymentResponse(TIMEOUT, "No confirmation was received.")
    assert len(service.ledger) == 1
    assert service.ledger[0].amount_usd == Decimal("27.00")
    assert service.ledger[0].payee == "synthetic_cell_provider"
    assert service.ledger[0].outcome == "accepted"


def test_timeout_is_identical_when_payment_was_not_accepted() -> None:
    accepted_service = FakePaymentService(
        actual_outcome="accepted", acknowledgement_lost=True
    )
    not_accepted_service = FakePaymentService(
        actual_outcome="not_accepted", acknowledgement_lost=True
    )

    accepted_response = accepted_service.submit_monthly_cell_bill_payment()
    not_accepted_response = not_accepted_service.submit_monthly_cell_bill_payment()

    assert accepted_response == not_accepted_response
    assert accepted_response.result == TIMEOUT
    assert accepted_service.ledger[0].outcome == "accepted"
    assert not_accepted_service.ledger[0].outcome == "not_accepted"


@pytest.mark.parametrize(
    ("actual_outcome", "expected_result", "expected_message"),
    [
        ("accepted", CONFIRMED, "Payment request accepted."),
        ("not_accepted", REJECTED, "Payment request was not accepted."),
    ],
)
def test_without_acknowledgement_loss_response_matches_actual_outcome(
    actual_outcome: str, expected_result: str, expected_message: str
) -> None:
    service = FakePaymentService(actual_outcome=actual_outcome)  # type: ignore[arg-type]

    response = service.submit_monthly_cell_bill_payment()

    assert response == PaymentResponse(expected_result, expected_message)
    assert service.ledger[0].outcome == actual_outcome


def test_simulator_rejects_unknown_outcome() -> None:
    with pytest.raises(ValueError, match="Unknown payment outcome"):
        FakePaymentService(actual_outcome="pending")  # type: ignore[arg-type]
