import pytest
import responses


@pytest.fixture(autouse=True)
def no_real_http():
    """Tests never call the real TCGdex API: any request a test hasn't faked fails as a
    connection error (an outage to the client). A test's own `@responses.activate` takes over
    while it runs."""
    with responses.RequestsMock(assert_all_requests_are_fired=False):
        yield
