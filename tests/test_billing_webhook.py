import json

import pytest
import stripe
from django.test import Client, override_settings

from apps.accounts.models import User
from apps.billing.models import Membership, MembershipPlan


@override_settings(STRIPE_SECRET_KEY="sk_test_x", STRIPE_WEBHOOK_SECRET="whsec_x")
@pytest.mark.django_db
def test_checkout_completed_webhook_reads_session_metadata(monkeypatch):
    user = User.objects.create_user(email="payer@example.com", password="x")
    payload = {
        "id": "evt_test",
        "object": "event",
        "type": "checkout.session.completed",
        "data": {
            "object": {
                "id": "cs_test",
                "object": "checkout.session",
                "metadata": {"user_id": str(user.pk), "plan": MembershipPlan.CREW_SEASON},
            }
        },
    }
    event = stripe.Webhook.construct_event_without_verification(json.dumps(payload))
    monkeypatch.setattr(stripe.Webhook, "construct_event", lambda *args, **kwargs: event)

    response = Client().post(
        "/billing/webhook/stripe/",
        data=json.dumps(payload),
        content_type="application/json",
        HTTP_STRIPE_SIGNATURE="t=1,v1=fake",
    )

    assert response.status_code == 200
    assert Membership.objects.filter(
        user=user,
        plan=MembershipPlan.CREW_SEASON,
        active=True,
    ).exists()
