"""Test runner that loads every shipped weni test module and applies the baseline."""

import importlib.metadata
import unittest

from django.core.exceptions import ImproperlyConfigured

from temba.tests.runner import TembaTestRunner

from weni_ci.baseline import compare_outcomes, summary_lines
from weni_ci.known_failures import KNOWN_FAILURES


def _is_test_module(path):
    if not path.startswith("weni/") or not path.endswith(".py") or path.endswith("/__init__.py"):
        return False
    name = path.rsplit("/", 1)[-1]
    if name == "tests.py" or name.startswith("test_"):
        return True
    parents = path.split("/")[:-1]
    return "tests" in parents


class _RecordingResult(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.outcomes = {}

    def addSuccess(self, test):
        super().addSuccess(test)
        # A failed subTest records the parent id first. addSuccess still runs
        # afterwards in Python 3.11, and must not clear that failure.
        self.outcomes.setdefault(test.id(), "PASS")

    def addFailure(self, test, err):
        super().addFailure(test, err)
        self.outcomes[test.id()] = "FAIL"

    def addError(self, test, err):
        super().addError(test, err)
        self.outcomes[test.id()] = "ERROR"

    def addSubTest(self, test, subtest, err):
        super().addSubTest(test, subtest, err)
        if err is None or self.outcomes.get(test.id()) == "ERROR":
            return
        if isinstance(err[1], test.failureException):
            self.outcomes[test.id()] = "FAIL"
        else:
            self.outcomes[test.id()] = "ERROR"

    def addSkip(self, test, reason):
        super().addSkip(test, reason)
        self.outcomes[test.id()] = "SKIP"

    def addUnexpectedSuccess(self, test):
        super().addUnexpectedSuccess(test)
        self.outcomes[test.id()] = "UNEXPECTED_SUCCESS"

    def addExpectedFailure(self, test, err):
        # expectedFailure is not a baseline outcome. Record it as a skip so the
        # comparison rejects it instead of hiding it.
        super().addExpectedFailure(test, err)
        self.outcomes[test.id()] = "SKIP"


class WeniTestRunner(TembaTestRunner):
    module_count = 0

    def build_suite(self, test_labels=None, extra_tests=None, **kwargs):
        if not test_labels:
            modules = self.discover_modules()
            if not modules:
                raise ImproperlyConfigured("weni-rp-apps distribution has no test modules")
            self.module_count = len(modules)
            test_labels = modules
        else:
            self.module_count = len(test_labels)
        return super().build_suite(test_labels, extra_tests=extra_tests, **kwargs)

    def discover_modules(self):
        try:
            distribution = importlib.metadata.distribution("weni-rp-apps")
        except importlib.metadata.PackageNotFoundError as exc:
            raise ImproperlyConfigured("weni-rp-apps is not installed") from exc
        files = distribution.files or []
        modules = sorted(
            path.as_posix()[: -len(".py")].replace("/", ".") for path in files if _is_test_module(path.as_posix())
        )
        if not modules:
            return []
        return modules + ["weni_ci.tests"]

    def run_suite(self, suite, **kwargs):
        runner_kwargs = self.get_test_runner_kwargs()
        # Passing warnings="default" would insert a catch-all in front of the
        # escalation filters installed by weni_ci.settings.
        runner_kwargs.pop("warnings", None)
        runner_kwargs["resultclass"] = _RecordingResult
        runner = self.test_runner(**runner_kwargs)
        return runner.run(suite)

    def suite_result(self, suite, result, **kwargs):
        outcomes = getattr(result, "outcomes", {})
        expected, unexpected, stale = compare_outcomes(list(outcomes), outcomes, KNOWN_FAILURES)
        stream = getattr(result, "stream", None)
        lines = [
            "weni test modules: %s" % self.module_count,
            "weni tests: %s" % len(outcomes),
        ]
        lines.extend(summary_lines("expected", expected, KNOWN_FAILURES))
        lines.extend(summary_lines("unexpected", unexpected, KNOWN_FAILURES))
        lines.extend(summary_lines("stale", stale, KNOWN_FAILURES))
        text = "\n".join(lines)
        if stream is not None:
            stream.writeln(text)
        else:
            print(text)
        return len(unexpected) + len(stale)
