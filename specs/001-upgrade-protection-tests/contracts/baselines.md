# Contract: the two baselines

**Date**: 2026-12-15
**Spec**: [../spec.md](../spec.md)
**Shapes**: [../data-model.md](../data-model.md)

## `compare_outcomes(loaded_ids, results, known_failures)`

Pure function in `ci/weni_ci/baseline.py`. No Django import. `results` maps a test id to one of `PASS`, `FAIL`, `ERROR`, `SKIP`, `UNEXPECTED_SUCCESS`. `known_failures` is the `KNOWN_FAILURES` dict.

Returns three lists of ids: `expected`, `unexpected`, `stale`.

| Situation | List |
|-----------|------|
| `FAIL` or `ERROR` entry, and the result is that outcome | `expected` |
| `FLAKY` entry, and the result is `PASS`, `FAIL`, or `ERROR` | `expected` |
| Result `FAIL` or `ERROR` with no entry | `unexpected` |
| Result `SKIP` or `UNEXPECTED_SUCCESS`, with or without an entry | `unexpected` |
| `FAIL` or `ERROR` entry whose result is `PASS` | `stale` |
| Entry whose id is not in `loaded_ids` | `stale` |

The run fails when `unexpected` or `stale` is non-empty. `expected` is printed and does not fail the run.

`BaselineComparisonTest` covers each row of the table, plus a `FLAKY` id reported on both a pass and a failure.

## `KNOWN_DEPRECATIONS` and the warning filters

`ci/weni_ci/settings.py` calls `warnings.filterwarnings` in this order:

1. `error` for `RemovedInDjango40Warning` and `RemovedInDjango41Warning` with `module=r"^weni\."`, skipping a category `django.utils.deprecation` does not have.
2. `error` for `RemovedInDjango41Warning` with `message=r"^'weni\."`.
3. `default` for each `KNOWN_DEPRECATIONS` entry, using that entry's `module` or `message`.

Step 3 wins over steps 1 and 2 for the warnings it matches, because the warnings registry gives precedence to the filter added last. `default` prints the warning. It does not ignore it and it does not raise.

`DeprecationBaselineTest` fails when any entry no longer emits. `WarningFilterTest` fails when a warning of either category, attributed to a `weni` module or a `'weni.*'` message that no entry names, does not raise, and when the same categories attributed to `temba` or `django` do raise.

## Who may edit them

| Change | Allowed in |
|--------|------------|
| Adding a `KNOWN_FAILURES` entry | This spec's capture (D-5), or a later spec that says why the suite gained a failure |
| Removing a `KNOWN_FAILURES` entry | The change that makes that test pass |
| Adding a `KNOWN_DEPRECATIONS` entry | Not allowed. A new emitter fails the run |
| Removing a `KNOWN_DEPRECATIONS` entry | The spec that replaces that `url()` call or removes that `default_app_config` |
