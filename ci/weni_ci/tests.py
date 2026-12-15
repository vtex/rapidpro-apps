"""Harness tests. Baseline comparison imports no Django."""

import unittest
import warnings

from weni_ci.baseline import ERROR, FAIL, PASS, SKIP, UNEXPECTED_SUCCESS, compare_outcomes, summary_lines
from weni_ci.known_failures import KNOWN_FAILURES

_FORBIDDEN_PREFIXES = (
    "weni.utils.tests",
    "weni.internal.msgs.tests.tests",
    "weni_ci.tests",
)


class BaselineComparisonTest(unittest.TestCase):
    def test_expected_failure_is_accepted(self):
        expected, unexpected, stale = compare_outcomes(["a"], {"a": FAIL}, {"a": {"outcome": FAIL}})
        self.assertEqual(expected, ["a"])
        self.assertEqual((unexpected, stale), ([], []))

    def test_expected_error_is_accepted(self):
        expected, unexpected, stale = compare_outcomes(["a"], {"a": ERROR}, {"a": {"outcome": ERROR}})
        self.assertEqual(expected, ["a"])
        self.assertEqual((unexpected, stale), ([], []))

    def test_unexpected_failure_is_rejected(self):
        expected, unexpected, stale = compare_outcomes(["a"], {"a": FAIL}, {})
        self.assertEqual(unexpected, ["a"])
        self.assertEqual((expected, stale), ([], []))

    def test_known_entry_that_passes_is_stale(self):
        expected, unexpected, stale = compare_outcomes(["a"], {"a": PASS}, {"a": {"outcome": FAIL}})
        self.assertEqual(stale, ["a"])
        self.assertEqual((expected, unexpected), ([], []))

    def test_unknown_id_is_stale(self):
        expected, unexpected, stale = compare_outcomes([], {}, {"missing": {"outcome": ERROR}})
        self.assertEqual(stale, ["missing"])
        self.assertEqual((expected, unexpected), ([], []))

    def test_skip_is_rejected_with_or_without_an_entry(self):
        for known in ({}, {"a": {"outcome": FAIL}}):
            with self.subTest(known=bool(known)):
                _, unexpected, _ = compare_outcomes(["a"], {"a": SKIP}, known)
                self.assertEqual(unexpected, ["a"])

    def test_unexpected_success_is_rejected(self):
        _, unexpected, _ = compare_outcomes(["a"], {"a": UNEXPECTED_SUCCESS}, {"a": {"outcome": FAIL}})
        self.assertEqual(unexpected, ["a"])

    def test_flaky_is_accepted_on_pass_and_failure_and_reported(self):
        known = {"a": {"outcome": "FLAKY", "reason": "environment: order varies"}}
        for result in (PASS, FAIL, ERROR):
            with self.subTest(result=result):
                expected, unexpected, stale = compare_outcomes(["a"], {"a": result}, known)
                self.assertEqual(expected, ["a"])
                self.assertEqual((unexpected, stale), ([], []))
                self.assertIn("environment: order varies", "\n".join(summary_lines("expected", expected, known)))

    def test_declared_failure_that_errors_is_unexpected(self):
        _, unexpected, stale = compare_outcomes(["a"], {"a": ERROR}, {"a": {"outcome": FAIL}})
        self.assertEqual(unexpected, ["a"])
        self.assertEqual(stale, [])

    def test_parity_and_harness_tests_are_not_baselined(self):
        for test_id in KNOWN_FAILURES:
            self.assertFalse(
                test_id.startswith(_FORBIDDEN_PREFIXES),
                "%s must not be in KNOWN_FAILURES" % test_id,
            )


class WarningFilterTest(unittest.TestCase):
    def test_unlisted_weni_warnings_raise_and_other_packages_do_not(self):
        from django.utils.deprecation import RemovedInDjango40Warning, RemovedInDjango41Warning

        for category in (RemovedInDjango40Warning, RemovedInDjango41Warning):
            with self.subTest(category=category.__name__):
                with self.assertRaises(category):
                    warnings.warn_explicit(
                        "probe",
                        category,
                        filename=__file__,
                        lineno=1,
                        module="weni.not_in_baseline",
                    )
        with self.assertRaises(RemovedInDjango41Warning):
            warnings.warn_explicit(
                "'weni.not_an_app' defines default_app_config = 'x'",
                RemovedInDjango41Warning,
                filename=__file__,
                lineno=1,
                module="django.apps.registry",
            )
        for module in ("temba.example", "django.example"):
            for category in (RemovedInDjango40Warning, RemovedInDjango41Warning):
                with self.subTest(module=module, category=category.__name__):
                    warnings.warn_explicit(
                        "probe",
                        category,
                        filename=__file__,
                        lineno=1,
                        module=module,
                    )


def _baseline_subject(entry):
    """Module or app path an entry names. The stored field is a regex."""
    if "module" in entry:
        pattern = entry["module"]
        if pattern.startswith("^") and pattern.endswith("$"):
            pattern = pattern[1:-1]
        return pattern.replace("\\.", ".")
    quoted = entry["message"].split("'", 2)[1]
    return quoted.replace("\\.", ".")


class DeprecationBaselineTest(unittest.TestCase):
    def test_every_entry_still_emits(self):
        import runpy

        from django.apps import AppConfig

        from weni_ci.deprecations import KNOWN_DEPRECATIONS

        for entry in KNOWN_DEPRECATIONS:
            subject = _baseline_subject(entry)
            with self.subTest(subject=subject):
                # No simplefilter here: catch_warnings records what the installed
                # filters let through, and restores them when the block exits.
                # "ignore" would record nothing; "error" raises.
                with warnings.catch_warnings(record=True) as caught:
                    if "module" in entry:
                        runpy.run_module(subject, run_name=subject)
                    else:
                        AppConfig.create(subject)
                categories = {item.category.__name__ for item in caught}
                self.assertIn(entry["category"], categories)
