import random
from urllib.parse import parse_qs, urlsplit

import pytest
import responses
from django.urls import reverse

from catalog import tcgdex

SERIES_URL = f"{tcgdex.BASE_URL}/series"
CARDS_URL = f"{tcgdex.BASE_URL}/cards"


def fake_newest_set(card_count=279, cards=14):
    """Scarlet & Violet's newest set is Paldea Evolved; its cards arrive out of number order."""
    responses.get(SERIES_URL, json=[{"id": "sv", "name": "Scarlet & Violet"}])
    responses.get(
        f"{SERIES_URL}/sv",
        json={
            "id": "sv",
            "name": "Scarlet & Violet",
            "releaseDate": "2023-03-31",
            "sets": [
                {"id": "sv01", "name": "Scarlet & Violet"},
                {"id": "sv02", "name": "Paldea Evolved"},
            ],
        },
    )
    responses.get(
        f"{tcgdex.BASE_URL}/sets/sv02",
        json={
            "id": "sv02",
            "name": "Paldea Evolved",
            "releaseDate": "2023-06-09",
            "cardCount": {"official": 193, "total": card_count},
        },
    )
    numbers = [f"{n:03}" for n in range(1, cards + 1)]
    random.Random(7).shuffle(numbers)
    responses.get(
        CARDS_URL,
        json=[
            {"id": f"sv02-{n}", "localId": n, "name": f"Card {n}", "image": f"https://img/sv02/{n}"}
            for n in numbers
        ],
    )


@pytest.mark.django_db
@responses.activate
def test_signed_out_visitors_see_the_newest_sets_first_12_cards_in_number_order(client):
    fake_newest_set()

    response = client.get(reverse("home"))

    html = response.content.decode()
    assert response.status_code == 200
    assert "Newest set" in html
    assert "Paldea Evolved" in html
    assert "Jun 9, 2023" in html
    shown = [f"Card {n:03}" for n in range(1, 13)]
    positions = [html.find(f">{name}<") for name in shown]
    assert all(p > 0 for p in positions) and positions == sorted(positions)
    assert ">Card 013<" not in html and ">Card 014<" not in html
    assert f'href="{reverse("catalog:card_detail", args=["sv02-001"])}"' in html
    assert "https://img/sv02/001/low.webp" in html
    assert f'href="{reverse("catalog:search")}?set=sv02"' in html
    assert "See all 279 cards" in html
    assert responses.calls[-1].request.params == {"set.id": "eq:sv02"}


@pytest.mark.django_db
@responses.activate
def test_the_home_page_still_loads_during_an_outage_with_a_message_and_retry(client):
    responses.get(SERIES_URL, status=503)

    response = client.get(reverse("home"))

    html = response.content.decode()
    assert response.status_code == 200
    assert "Track the Pokémon cards you own" in html  # the welcome banner still renders
    assert "Newest set" in html
    assert "We couldn't load the newest set from TCGdex, the card database." in html
    assert "data-search-countdown=" in html  # the countdown to the automatic retry
    assert f'hx-get="{reverse("home")}"' in html and 'hx-trigger="load delay:' in html
    assert "X-User-Retry" in html  # the Retry button checks TCGdex even while the breaker is open


@pytest.mark.django_db
@responses.activate
def test_repeat_home_page_loads_do_not_call_tcgdex(client):
    fake_newest_set()
    client.get(reverse("home"))
    calls_after_first = len(responses.calls)

    html = client.get(reverse("home")).content.decode()

    assert "Paldea Evolved" in html
    assert len(responses.calls) == calls_after_first


@pytest.mark.django_db
@pytest.mark.parametrize(
    "target",
    [
        pytest.param(reverse("catalog:card_detail", args=["sv02-001"]), id="card"),
        pytest.param(f"{reverse('catalog:search')}?set=sv02", id="see-all"),
    ],
)
def test_signed_out_clicks_go_to_sign_in_and_then_on_to_the_target(client, target):
    response = client.get(target)

    assert response.status_code == 302
    redirect = urlsplit(response.url)
    assert redirect.path == reverse("login")
    assert parse_qs(redirect.query) == {"next": [target]}


@pytest.mark.django_db
@responses.activate
def test_an_automatic_retry_swaps_just_the_section_without_probing_the_breaker(client):
    responses.get(SERIES_URL, status=503)
    client.get(reverse("home"))  # trips the breaker
    fake_newest_set()

    html = client.get(reverse("home"), headers={"HX-Request": "true"}).content.decode()

    assert html.lstrip().startswith('<section id="newest-set"')
    assert "We couldn't load the newest set" in html
    assert len(responses.calls) == 1  # failed fast while the breaker is open


@pytest.mark.django_db
@responses.activate
def test_retry_checks_tcgdex_despite_the_breaker_and_shows_the_set(client):
    responses.get(SERIES_URL, status=503)
    client.get(reverse("home"))  # trips the breaker
    responses.replace(responses.GET, SERIES_URL, json=[{"id": "sv", "name": "Scarlet & Violet"}])
    fake_newest_set()

    html = client.get(
        reverse("home"), headers={"HX-Request": "true", "X-User-Retry": "1"}
    ).content.decode()

    assert "<!doctype" not in html.lower()
    assert "Paldea Evolved" in html and "See all 279 cards" in html
