import importlib
import logging

from django.core import mail
from django.test import override_settings


def test_prod_site_domain_is_sailwithme_net():
    from config.settings import prod

    importlib.reload(prod)

    assert prod.SITE_DOMAIN == "sailwithme.net"
    assert "sailwithme.net" in prod.ALLOWED_HOSTS
    assert "www.sailwithme.net" in prod.ALLOWED_HOSTS
    assert prod.CSRF_TRUSTED_ORIGINS == [
        "https://sailwithme.net",
        "https://www.sailwithme.net",
    ]
    assert prod.ACCOUNT_DEFAULT_HTTP_PROTOCOL == "https"
    assert prod.DEFAULT_FROM_EMAIL.endswith("@sailwithme.net>")
    assert prod.ADMINS == [("Sail with Me", "contact@sailwithme.net")]
    assert prod.SERVER_EMAIL == prod.DEFAULT_FROM_EMAIL
    assert prod.EMAIL_SUBJECT_PREFIX == "[Sail with Me] "


@override_settings(
    DEBUG=False,
    ADMINS=[("Sail with Me", "contact@sailwithme.net")],
    EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
    SERVER_EMAIL="Sail with Me <noreply@sailwithme.net>",
    EMAIL_SUBJECT_PREFIX="[Sail with Me] ",
)
def test_request_errors_email_traceback_to_contact():
    mail.outbox.clear()
    logger = logging.getLogger("django.request")
    try:
        raise RuntimeError("prod traceback")
    except RuntimeError:
        logger.exception("Internal Server Error: /boom")

    assert len(mail.outbox) == 1
    message = mail.outbox[0]
    assert message.to == ["contact@sailwithme.net"]
    assert message.subject.startswith("[Sail with Me] ")
    assert "Traceback (most recent call last)" in message.body
    assert "RuntimeError" in message.body
    assert "prod traceback" in message.body
