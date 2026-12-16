# Data Model: Django upgrade protection tests and PR CI

**Date**: 2026-12-15
**Spec**: [spec.md](spec.md)

No Django model, migration, or database table is added. The feature's state is two Python constants in `ci/weni_ci/`, which is outside the published package. Both are versioned with the code and shrink over time.

## KnownFailure

One entry of `KNOWN_FAILURES` in `ci/weni_ci/known_failures.py`. The dict is keyed by the unittest id (`<module>.<Class>.<method>`).

| Field | Required | Rule |
|-------|----------|------|
| key (test id) | yes | The id `TestCase.id()` returns. Unique. Must name a test the runner loaded. |
| `outcome` | yes | `FAIL`, `ERROR`, or `FLAKY`. No `SKIP` and no `PASS`. |
| `reason` | yes | One of `environment`, `app-not-installed`, `code-defect`, `flows-drift`, plus a sentence that names the missing service, the app, the defect, or the Flows change. |
| `follow_up` | yes | A spec path in this repository or an issue URL that will remove the entry. |

**Relationships**: none across entries. An entry does not reference a `KnownDeprecation`.

**Validation, applied by `compare_outcomes` on every run**:

- A loaded test that fails or errors without an entry fails the run.
- An entry with `FAIL` or `ERROR` whose test passed fails the run. The entry is stale and must be deleted in the change that fixed it.
- An entry whose id was not loaded fails the run.
- A `FLAKY` entry accepts a pass, a failure, or an error, and the summary prints it on every run.
- A skip, from any test, fails the run. The baseline cannot list one.
- The parity tests and `weni_ci.tests` have no entries. The review of the pull request checks this, and a test in `weni_ci.tests` asserts its own module and the two parity modules are absent from the dict.

**State**: the dict starts empty. After the three capture runs (spec D-5) it holds the failures that failed all three times, or `FLAKY` for an id whose outcome differed. From then on it only shrinks, unless a later spec justifies an addition in its own text.

## KnownDeprecation

One entry of `KNOWN_DEPRECATIONS` in `ci/weni_ci/deprecations.py`. A tuple, one entry per emitter.

| Field | Required | Rule |
|-------|----------|------|
| `category` | yes | `RemovedInDjango40Warning` or `RemovedInDjango41Warning`. A category this Django does not define is skipped, not faked. |
| `module` | one of `module` or `message` | Regex matched by `warnings.filterwarnings` against the emitting module. Anchored, so `weni.s3.urls` does not cover another module. Used for the five `url()` modules. |
| `message` | one of `module` or `message` | Regex matched against the warning message. Used for the twelve `default_app_config` warnings, whose module is `django.apps.registry`. Anchored on the quoted app path, for example `^'weni\.s3' defines default_app_config`. |
| `reason` | yes | Names the emitter and the follow-up spec that will remove the entry by replacing the API. |

**Validation**:

- The overlay registers each entry with action `default` after the escalation filters, so the entry is printed and does not raise.
- `DeprecationBaselineTest` emits each one (import the `urls` module under its own name, or call `AppConfig.create`) and fails when the warning is absent. An entry whose emitter was removed cannot stay.
- A warning of the two categories from `weni` that matches no entry raises, during `django.setup()` and during the tests.

**State**: at the survey commit the tuple has 17 entries (5 modules + 12 apps). It only shrinks, one entry per API replacement in a later spec.

## What is not state

- The parity literals are constants inside the test classes. They are specified in [contracts/parity-tests.md](contracts/parity-tests.md) and are not a stored entity.
- CI run history lives in GitHub Actions, not in this repository.
- `manage.py migrate` in the job applies migrations that already exist. This feature adds none, and the previous package version keeps working because the schema is untouched.
