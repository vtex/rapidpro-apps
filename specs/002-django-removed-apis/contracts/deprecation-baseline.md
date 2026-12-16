# Contract: deprecation baseline after the emitters are gone

**Date**: 2026-12-15
**Spec**: [../spec.md](../spec.md)

Not a shipped interface. `ci/` is outside the wheel. This is the contract spec 001 left for the spec that replaces the APIs: a `KNOWN_DEPRECATIONS` entry is removed by that spec, and a new entry is not added.

## After this change

`ci/weni_ci/deprecations.py` defines `KNOWN_DEPRECATIONS = ()`. The five `url()` rows and the twelve `default_app_config` rows are gone. `_URL_MODULES` and `_DEFAULT_APP_CONFIGS` are gone.

`ci/weni_ci/settings.py` is not edited. It still:

1. sets `RemovedInDjango40Warning` and `RemovedInDjango41Warning` to `error` for `module=r"^weni\."`;
2. sets `RemovedInDjango41Warning` to `error` for `message=r"^'weni\."`;
3. registers action `default` for each entry of `KNOWN_DEPRECATIONS`.

Step 3 adds nothing when the tuple is empty. A warning of either category attributed to `weni.*` raises. Warnings of those categories attributed to `temba.*` or `django.*` are not escalated by this overlay. `RemovedInDjango50Warning` (what `pytz` emits) is not escalated.

## Proof

`weni_ci.tests.DeprecationBaselineTest` passes. It would fail if any of the seventeen rows were left behind, because it requires each row to emit. `weni_ci.tests.WarningFilterTest` passes and still raises on `module="weni.not_in_baseline"` and on a `'weni.not_an_app' defines default_app_config` message. The `tests` job is green, which is the proof that `django.setup()` no longer hits those emitters.
