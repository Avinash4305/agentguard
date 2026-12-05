import httpx

from .features import count_fields, describe


def run():
    assert count_fields({"a": 1, "b": {"c": 2}}) == 3
    assert count_fields([{"x": 1}, {"x": 2}]) == 2
    assert count_fields("plain text") == 0

    r = httpx.Response(200, json=[{"name": "Asha", "email": "asha.rao@example.com"}])
    row = describe(r)
    assert row["status"] == 200
    assert row["field_count"] == 2
    assert row["pii_count"] == 1
    assert set(row) == {"status", "response_size", "field_count", "latency_ms", "pii_count"}

    assert describe(httpx.Response(401, text="not json"))["field_count"] == 0

    print("All feature tests passed")


if __name__ == "__main__":
    run()