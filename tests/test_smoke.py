import pytest
from django.urls import reverse
from django.utils.translation import override


@pytest.mark.django_db
def test_home(client):
    response = client.get(reverse("home"))
    assert response.status_code == 200
    assert b"Sail with Me" in response.content or b"equipage" in response.content


def test_server_error_renders_without_request_context():
    """Django's 500 handler renders 500.html with an empty context."""
    from django.template.loader import get_template
    from django.test import RequestFactory
    from django.views.defaults import server_error

    html = get_template("500.html").render({})
    assert "error500" in html
    assert "Back to home" in html
    assert "contact@sailwithme.net" in html
    assert "Server Error (500)" not in html

    with override("fr"):
        html_fr = get_template("500.html").render({})
    assert "Retour à l'accueil" in html_fr
    assert "Erreur 500" in html_fr

    response = server_error(RequestFactory().get("/"))
    assert response.status_code == 500
    body = response.content.decode()
    assert 'class="error500"' in body
    assert "theme.css" in body
    assert "Server Error (500)" not in body
