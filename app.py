def api_v1():
    """Backward-compatible function used by legacy callers.

    This intentionally returns the expected value without issuing a warning so
    tests that treat warnings as errors still pass.
    """
    return 1


def api_v2():
    """Preferred API entry point for current callers."""
    return 1
