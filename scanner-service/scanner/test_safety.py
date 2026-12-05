from .main import do_scan, TARGETS


def run():
    TARGETS["blocked_test"] = "http://example.com"
    try:
        do_scan("blocked_test")
    except ValueError as e:
        print("Refused as expected:", e)
    else:
        raise AssertionError("Scanner scanned a non-local target!")
    finally:
        TARGETS.pop("blocked_test", None)
    print("Safety test passed")


if __name__ == "__main__":
    run()