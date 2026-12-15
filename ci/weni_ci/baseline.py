"""Compare one test run with KNOWN_FAILURES.

This module does not import Django, so its tests run without the Flows checkout.
"""

PASS = "PASS"
FAIL = "FAIL"
ERROR = "ERROR"
SKIP = "SKIP"
UNEXPECTED_SUCCESS = "UNEXPECTED_SUCCESS"

_FAILING = (FAIL, ERROR)


def compare_outcomes(loaded_ids, results, known_failures):
    """Return ``(expected, unexpected, stale)`` lists of test ids.

    A ``FAIL`` or ``ERROR`` entry whose result is that outcome is expected. A
    ``FLAKY`` entry with ``PASS``, ``FAIL``, or ``ERROR`` is expected. A failure
    with no entry is unexpected. ``SKIP`` and ``UNEXPECTED_SUCCESS`` are
    unexpected with or without an entry. A ``FAIL`` or ``ERROR`` entry that
    passed, and an entry whose id was not loaded, are stale. A declared
    ``FAIL`` that instead errors (or the reverse) is unexpected.
    """
    loaded = set(loaded_ids)
    expected = []
    unexpected = []
    stale = []

    for test_id in sorted(loaded):
        result = results.get(test_id)
        entry = known_failures.get(test_id)
        if result in (SKIP, UNEXPECTED_SUCCESS):
            unexpected.append(test_id)
            continue
        if entry is None:
            if result in _FAILING:
                unexpected.append(test_id)
            continue
        outcome = entry["outcome"]
        if outcome == "FLAKY" and result in (PASS, FAIL, ERROR):
            expected.append(test_id)
        elif outcome in _FAILING and result == outcome:
            expected.append(test_id)
        elif outcome in _FAILING and result == PASS:
            stale.append(test_id)
        else:
            unexpected.append(test_id)

    for test_id in sorted(known_failures):
        if test_id not in loaded:
            stale.append(test_id)

    return expected, unexpected, stale


def summary_lines(title, test_ids, known_failures):
    """Lines for one summary list. Expected entries include their reason."""
    lines = ["%s:" % title]
    for test_id in test_ids:
        entry = known_failures.get(test_id)
        if title == "expected" and entry is not None:
            lines.append("  %s (%s)" % (test_id, entry.get("reason", "")))
        else:
            lines.append("  %s" % test_id)
    return lines
