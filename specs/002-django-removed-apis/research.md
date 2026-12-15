# Research: Replace Django 4.0 and 4.1 APIs removed from weni-rp-apps

**Date**: 2026-12-15
**Spec**: [spec.md](spec.md)

No item in Technical Context is unresolved. The measurements below fix how the spec's decisions are executed.

## R1. `django-upgrade` 1.33.0 rewrites four of the five patterns to `path()`

**Decision**: Hand-edit `url(` to `re_path(` and keep the regex argument byte-for-byte. The check is `django-upgrade --target-version 5.2 --skip django_urls` on the five `urls.py` files and the fourteen `__init__.py` files. It must exit 0. The tool is not added to `pyproject.toml`.

**Rationale**: Measured on django-upgrade 1.33.0 (2026-12-15) against copies of the five modules. Without `--skip django_urls` the fixer `django_urls` (enabled for every target ≥ 2.0, so also for 5.2) rewrites:

| File | Today | What 1.33.0 writes |
|------|--------|--------------------|
| `weni/auth/urls.py` | `url(r"^oidc/", include(...))` | `path("oidc/", include(...))` |
| `weni/ticketer_queues/urls.py` | `url(r"ticketer_queues$", ...)` | `path("ticketer_queues", ...)` |
| `weni/channel_stats/urls.py` | `url(r"^channel_stats$", ...)` | `path("channel_stats", ...)` |
| `weni/analytics_api/urls.py` | `url(r"^analytics/contacts/$", ...)` | `path("analytics/contacts/", ...)` |
| `weni/s3/urls.py` | `url(r"^file/(?P<path>[\w\-./]+)$", ...)` | `re_path` with the same regex |

The `s3` group is not one of the fixer's converters (`[^/]+`, `[0-9]+`, `[-a-zA-Z0-9_]+`, the UUID pattern, `.+`). The same command run again on files that already use `re_path` with those regexes still rewrites the four literal patterns. `--skip django_urls` leaves a `re_path` file untouched and still enables `default_app_config`. When the tool rewrites a file it exits 1; a clean run exits 0.

On Django 3.2, `django.conf.urls.url` warns and returns `re_path(regex, view, kwargs, name)`. The same regex is the same resolver.

**Alternatives considered**: Accepting the four `path()` rewrites so the unfiltered command is a no-op. Rejected in spec D-1. It drops `r"ticketer_queues$"` and would hand `format_suffix_patterns` a `RoutePattern` instead of the regex pattern the parity literals were captured from. Running an older django-upgrade that does not rewrite `re_path` to `path()` (before 1.7.0). Rejected: the check would pass for a reason that disappears on the current release.

## R2. The fourteen `__init__.py` files become zero-byte files

**Decision**: Delete the `default_app_config` line and leave each file with length 0. Do not delete the file.

**Rationale**: django-upgrade 1.33.0's `default_app_config` fixer, which only edits files named `__init__.py`, removes the assignment and leaves a 0-byte file. A second run on that 0-byte file does not rewrite it and exits 0. A file whose only byte is `\n` is also left alone by that fixer. `pre-commit-hooks` `end-of-file-fixer` v4.4.0 (the rev in `.pre-commit-config.yaml`) is not equally tolerant: `fix_file` returns 0 on an empty file because `seek(-1, SEEK_END)` raises `OSError`, and it truncates a file that contains only newlines back to empty and returns 1. The `lint` job fails when a hook modifies a file, so a newline-only `__init__.py` fails `lint` once and would pass on the next run as a 0-byte file. Writing 0 bytes the first time keeps both tools quiet. Deleting the file would make the directory a namespace package.

**Alternatives considered**: A trailing newline. django-upgrade leaves it, and `end-of-file-fixer` then empties it and fails the hook. Rejected. Removing the seven gRPC files from the edit. Rejected: they are part of the fourteen, and the fixer rewrites them.

## R3. Baseline entries leave in the same commit as the emitters they name

**Decision**: Two commits, each green on its own if the suite is run.

1. The five `urls.py` edits together with deletion of the five `RemovedInDjango40Warning` entries (`_URL_MODULES`).
2. The fourteen `__init__.py` edits together with deletion of the twelve `RemovedInDjango41Warning` entries (`_DEFAULT_APP_CONFIGS`). The changelog bullet rides this commit.

After commit 2, both helpers are gone and `KNOWN_DEPRECATIONS = ()`. `ci/weni_ci/settings.py` and `ci/weni_ci/tests.py` are not edited. The settings loop over an empty tuple adds no `default` filter. `DeprecationBaselineTest` iterates the tuple and passes when it is empty. `WarningFilterTest` does not read the tuple; it already raises on an unlisted `weni.*` warning of either category.

**Rationale**: `DeprecationBaselineTest` fails when an entry's emitter no longer warns. The error filters in `ci/weni_ci/settings.py` raise during `django.setup()` when an emitter warns and no entry exempts it. Either half landing alone makes `tests` red. Spec Principle XX asks for the baseline rows of a commit to travel with the emitters that commit removes. The two uninstalled apps (`weni.grpc.channel`, `weni.grpc.classifier`) have no baseline row; they are only in commit 2.

**Alternatives considered**: One commit for everything. Also green, and simpler, but it mixes two replacements spec XX already names separately. Emptying the baseline first, then editing the emitters. The suite cannot start until the emitters are gone.

## R4. Django 3.2 already selects the single `AppConfig` these attributes name

**Decision**: Do not edit any `apps.py`. Do not set `default = False`.

**Rationale**: Each of the fourteen `default_app_config` strings is `weni.<pkg>.apps.<Class>`, and that module contains exactly one `AppConfig` subclass. None of them sets `default = False`. Django 3.2 (the version in the Flows lockfile, 3.2.25) uses that subclass when `default_app_config` is absent, which is how `weni.activities`, `weni.internal`, `weni.success_orgs` and `weni.grpc.billing` already load. `AppConfigParityTest` pins the class path and label, including `weni.auth` / `weni_auth`. Flows installs module paths (`weni.s3`), not the `AppConfig` path, so the discovery path is the one production uses.

**Alternatives considered**: Point `INSTALLED_APPS` at the class path. That setting lives in Flows, which this spec does not change, and it is unnecessary on 3.2.

## R5. `include` moves to `django.urls` without a behavior change

**Decision**: `weni/auth/urls.py` starts with one import, `from django.urls import include, path, re_path`, and the oidc route becomes `re_path(r"^oidc/", include("mozilla_django_oidc.urls"))`. The four existing `path()` routes stay, converters included.

**Rationale**: `django.conf.urls.include` is the `include` re-exported from `django.urls`. The call arguments do not change. The merged import is one line, under the black line length of 119, so `lint` does not reformat it. django-upgrade's own rewrite of this file, which this plan does not apply, left a duplicate `from django.urls import path` because the file already imported `path`. The hand edit does not.

**Alternatives considered**: Keep `include` imported from `django.conf.urls`. The spec requires the move. `django.conf.urls.include` still exists in Django 4 and 5, so this is not what makes Django 4.2 load; `url` is.
