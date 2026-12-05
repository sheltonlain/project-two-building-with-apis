"""Console client for the Pokedex app's own REST API (not TCGdex).

It has two commands:

    list    GET /api/collection/ with query parameters and print the matching entries.
    update  PATCH one field (quantity or notes) of one collection entry, printing it
            before and after the change.

Start the site first (`uv run python manage.py runserver`), then copy your API token from
the Account page. Pass it with --token, or set it once in the shell so it stays out of your
shell history:

    PowerShell:  $env:POKEDEX_API_TOKEN = "<your token>"
    bash:        export POKEDEX_API_TOKEN="<your token>"

Examples, run from the project root:

    uv run python scripts/api_client.py list --search pikachu --ordering=-price
    uv run python scripts/api_client.py list --variant holo --page 2
    uv run python scripts/api_client.py update 12 --quantity 3
    uv run python scripts/api_client.py update 12 --notes "Bought at the card show"

Set POKEDEX_API_URL (or pass --base-url) to point at a server other than
http://127.0.0.1:8000/api.
"""

import argparse
import os
import sys

import requests

DEFAULT_BASE_URL = "http://127.0.0.1:8000/api"
TIMEOUT_SECONDS = 10


class APIError(Exception):
    """Raised when a request to the Pokedex API fails, with a message fit for the user."""


class PokedexAPI:
    """A small wrapper around the collection endpoints, authenticated with a DRF token."""

    def __init__(self, base_url, token):
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        self.session.headers.update(
            {"Authorization": f"Token {token}", "Accept": "application/json"}
        )

    def _request(self, method, path, **kwargs):
        url = f"{self.base_url}/{path}"
        try:
            response = self.session.request(method, url, timeout=TIMEOUT_SECONDS, **kwargs)
        except requests.exceptions.Timeout:
            raise APIError(
                f"The server did not respond within {TIMEOUT_SECONDS} seconds. Try again."
            ) from None
        except requests.exceptions.ConnectionError:
            raise APIError(
                f"Could not connect to {self.base_url}. Check that the site is running "
                "(uv run python manage.py runserver) and the URL is right."
            ) from None
        except requests.exceptions.RequestException as exc:
            raise APIError(f"The request failed: {exc}") from exc

        if response.status_code == 204:
            return None
        if response.status_code == 401:
            raise APIError("The API didn't accept the token. Copy it again from the Account page.")
        if response.status_code == 404:
            raise APIError(
                "No such entry in your collection. Run the list command to see your IDs."
            )
        if response.status_code == 400:
            raise APIError(f"The API rejected the request: {_describe_errors(response)}")
        if not response.ok:
            raise APIError(
                f"The API returned HTTP {response.status_code}: {_describe_errors(response)}"
            )

        try:
            return response.json()
        except ValueError:
            raise APIError("The API sent a response that was not valid JSON.") from None

    def list_collection(self, params):
        return self._request("GET", "collection/", params=params)

    def get_entry(self, entry_id):
        return self._request("GET", f"collection/{entry_id}/")

    def update_entry(self, entry_id, changes):
        return self._request("PATCH", f"collection/{entry_id}/", json=changes)


def _describe_errors(response):
    """Flatten DRF's error JSON ({"field": ["message"]} or {"detail": "..."}) into one line."""
    try:
        data = response.json()
    except ValueError:
        return response.text[:200] or "no details given"
    if isinstance(data, dict):
        parts = []
        for field, messages in data.items():
            if isinstance(messages, list):
                messages = " ".join(str(message) for message in messages)
            parts.append(str(messages) if field == "detail" else f"{field}: {messages}")
        return "; ".join(parts)
    return str(data)


def _money(value):
    return f"${value}" if value is not None else "n/a"


def show_entry(entry, heading=None):
    card = entry.get("card") or {}
    if heading:
        print(f"\n{heading}")
    print("-" * 50)
    print(f"  Entry ID:     {entry.get('id')}")
    print(f"  Card:         {card.get('name', '?')}  ({card.get('id', '?')})")
    print(f"  Set:          {card.get('set_name') or 'n/a'}  #{card.get('local_id') or '?'}")
    print(f"  Rarity:       {card.get('rarity') or 'n/a'}")
    print(f"  Variant:      {entry.get('variant')}")
    print(f"  Quantity:     {entry.get('quantity')}")
    print(f"  Market price: {_money(entry.get('market_price'))}")
    print(f"  Notes:        {entry.get('notes') or '(none)'}")
    print(f"  Updated:      {entry.get('updated')}")
    print("-" * 50)


def run_list(api, args):
    params = {
        "search": args.search,
        "set": args.set,
        "rarity": args.rarity,
        "variant": args.variant,
        "ordering": args.ordering,
        "page": args.page,
    }
    params = {name: value for name, value in params.items() if value not in (None, "")}

    page = api.list_collection(params)
    results = page.get("results", [])
    shown = ", ".join(f"{name}={value}" for name, value in params.items()) or "none"
    print(f"GET {api.base_url}/collection/  (query parameters: {shown})")
    print(f"{page.get('count', 0)} matching entries; showing {len(results)} on this page.\n")

    if not results:
        print("No entries match. Try a broader search or fewer filters.")
        return

    print(f"  {'ID':>5}  {'Card':<28} {'Set':<22} {'Variant':<13} {'Qty':>3}  {'Price':>9}")
    for entry in results:
        card = entry.get("card") or {}
        print(
            f"  {entry.get('id'):>5}  {card.get('name', '?')[:28]:<28} "
            f"{(card.get('set_name') or '')[:22]:<22} {entry.get('variant', ''):<13} "
            f"{entry.get('quantity', ''):>3}  {_money(entry.get('market_price')):>9}"
        )
    if page.get("next"):
        next_page = (args.page or 1) + 1
        print(f"\nMore entries on the next page: add --page {next_page}.")


def run_update(api, args):
    if args.quantity is not None:
        changes = {"quantity": args.quantity}
    else:
        changes = {"notes": args.notes}
    field, value = next(iter(changes.items()))

    before = api.get_entry(args.entry_id)
    show_entry(before, heading=f"BEFORE  (GET {api.base_url}/collection/{args.entry_id}/)")

    print(f"\nPATCH {api.base_url}/collection/{args.entry_id}/  {{{field!r}: {value!r}}}")
    after = api.update_entry(args.entry_id, changes)

    if after is None:  # quantity 0 deletes the entry; the API answers 204 No Content
        print("\nAFTER\n  The entry was deleted (quantity 0 removes it from your collection).")
        return
    show_entry(after, heading="AFTER")
    print(f"\n{field}: {before.get(field)!r} -> {after.get(field)!r}")


def build_parser():
    parser = argparse.ArgumentParser(description="Use the Pokedex app's REST API from the console.")
    parser.add_argument(
        "--base-url",
        default=os.environ.get("POKEDEX_API_URL", DEFAULT_BASE_URL),
        help=f"API root (default: $POKEDEX_API_URL or {DEFAULT_BASE_URL})",
    )
    parser.add_argument(
        "--token",
        default=os.environ.get("POKEDEX_API_TOKEN"),
        help="API token from the Account page (default: $POKEDEX_API_TOKEN)",
    )
    commands = parser.add_subparsers(dest="command", required=True)

    list_cmd = commands.add_parser("list", help="List your collection entries with filters.")
    list_cmd.add_argument("--search", help="Card name or notes contain this text")
    list_cmd.add_argument("--set", help="TCGdex set ID, e.g. sv03.5")
    list_cmd.add_argument("--rarity", help="Rarity, e.g. 'Rare Holo'")
    list_cmd.add_argument(
        "--variant", choices=["normal", "reverse", "holo", "first_edition", "w_promo"]
    )
    list_cmd.add_argument(
        "--ordering",
        help="Sort key, e.g. name, -price, -value (write --ordering=-price for a descending sort)",
    )
    list_cmd.add_argument("--page", type=int, help="Page number (24 entries per page)")
    list_cmd.set_defaults(handler=run_list)

    update_cmd = commands.add_parser("update", help="Change one field of one collection entry.")
    update_cmd.add_argument("entry_id", type=int, help="Entry ID, as the list command shows it")
    field = update_cmd.add_mutually_exclusive_group(required=True)
    field.add_argument("--quantity", type=int, help="New quantity (0 deletes the entry)")
    field.add_argument("--notes", help="New notes text")
    update_cmd.set_defaults(handler=run_update)
    return parser


def main():
    args = build_parser().parse_args()
    if not args.token:
        print(
            "No API token given. Copy it from the Account page, then pass --token or set "
            "POKEDEX_API_TOKEN.",
            file=sys.stderr,
        )
        return 2
    try:
        args.handler(PokedexAPI(args.base_url, args.token), args)
    except APIError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
