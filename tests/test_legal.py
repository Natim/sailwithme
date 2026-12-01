import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_cgu_page(client):
    response = client.get(reverse("cgu"))
    assert response.status_code == 200
    assert b"SAS CLOUDY" in response.content
    assert reverse("privacy") in response.content.decode()


@pytest.mark.django_db
def test_privacy_page(client):
    response = client.get(reverse("privacy"))
    assert response.status_code == 200
    body = response.content.decode()
    assert "SAS CLOUDY" in body
    assert "mailto:contact@sailwithme.net" in body
    assert "contact@sailwithme.net" in body
    french = client.get(reverse("privacy"), HTTP_ACCEPT_LANGUAGE="fr")
    french_body = french.content.decode()
    assert "Politique de confidentialité" in french_body
    assert "Suppression de mes données" in french_body
    assert reverse("privacy") in client.get(reverse("home")).content.decode()
    signup = client.get(reverse("account_signup"))
    assert reverse("privacy") in signup.content.decode()
    assert reverse("cgu") in signup.content.decode()


@pytest.mark.django_db
def test_cloudy_cross_link(client):
    response = client.get(reverse("cloudy"))
    assert response.status_code == 200
    body = response.content.decode()
    assert "https://www.cloudy.fr/" in body
    assert "logbook" in body.lower()
    assert "support@cloudy.fr" in body
    home = client.get(reverse("home"))
    assert reverse("cloudy") in home.content.decode()
    french = client.get(reverse("cloudy"), HTTP_ACCEPT_LANGUAGE="fr")
    assert "carnet de vol" in french.content.decode()
    assert "Carnet Cloudy" in client.get(reverse("home"), HTTP_ACCEPT_LANGUAGE="fr").content.decode()
