from .detectors import scan_text, luhn_ok


def run():
    r = scan_text("contact asha.rao@example.com or +91-9876543210")
    assert r["pii"] == {"email": 1, "phone": 1}, r

    r = scan_text("card 4111 1111 1111 1111")
    assert r["pii"] == {"card": 1}, r

    assert luhn_ok("4111111111111111") is True
    assert luhn_ok("4111111111111112") is False
    assert scan_text("card 4111 1111 1111 1112")["pii"] == {}   # fails Luhn, not a card

    assert scan_text("order 55000 amount 12000") == {"pii": {}, "secrets": {}}

    r = scan_text('{"api_key": "sk_live_FAKEKEY0000000000000000"}')
    assert len(r["secrets"]) == 1, r        # specific + generic pattern, same value -> counted once

    r = scan_text("eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxMjM0NTYifQ.abcDEF123_-xyz")
    assert list(r["secrets"].values()) == ["jwt"], r

    print("All detector tests passed")


if __name__ == "__main__":
    run()
