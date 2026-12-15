# Engineering Specification: Replace Django 4.0 and 4.1 APIs removed from weni-rp-apps

**Repository**: weni-ai/rapidpro-apps (package `weni-rp-apps`) — backend

**Feature Branch**: `002-django-removed-apis`

**Created**: 2026-12-15

**Status**: Draft

**Context**: Counterpart, in this repository, of Flows spec [026-django-upgrade-stage0-removed-apis](https://github.com/weni-ai/flows/blob/3d749c981ea8013de832ec372b115bb198299ed7/specs/026-django-upgrade-stage0-removed-apis/spec.md), read at commit `3d749c981ea8013de832ec372b115bb198299ed7` on branch `refactor/django-upgrade-026-removed-apis` (not on Flows `main`). It sits inside the umbrella plan [weni-ai/flows `specs/024-django-5-2-upgrade`](https://github.com/weni-ai/flows/blob/2a9fb4c5e2b06a992bcbdf88e3a61889c60a4387/specs/024-django-5-2-upgrade/spec.md), at commit `2a9fb4c5e2b06a992bcbdf88e3a61889c60a4387`. That commit is the last one that changed the umbrella file, it is on Flows `main`, and `git diff 2a9fb4c5e2b06a992bcbdf88e3a61889c60a4387 origin/main -- specs/024-django-5-2-upgrade/spec.md` is empty. The umbrella makes a `weni-rp-apps` release that still runs on Django 3.2, and no longer calls APIs Django 4.0 removes, a precondition of Flows stage 1 (the `weni-rp-apps` row of "Bloqueios de dependências", and user-story scenario 3 for the `weni/` routes). The umbrella and Flows 026 are context, not a Product Spec: nothing here is inherited, and their requirements bind only Flows. This repository's slice is the two APIs its own code still calls: `django.conf.urls.url` and `default_app_config`.

**Cycle**: Lite. The edits and the checks are fully specified below. `/speckit-plan` remains available; it is not required to start implementation.

## Origin Without Product Spec

- Product Spec: none
- Problem: Five URL modules still call `django.conf.urls.url`, which Django 4.0 removes, and fourteen package `__init__.py` files still assign `default_app_config`, which Django 4.1 removes. While those calls remain, a `weni-rp-apps` release cannot load under Django 4.2, and the CI deprecation baseline keeps printing the warnings instead of failing on them.
- Acceptance criteria:
  - AC-1: `weni/auth/urls.py`, `weni/s3/urls.py`, `weni/ticketer_queues/urls.py`, `weni/channel_stats/urls.py` and `weni/analytics_api/urls.py` no longer import or call `django.conf.urls.url`. Each former `url()` call is `django.urls.re_path` with the same regex string. `weni/auth/urls.py` imports `include` from `django.urls`. None of those five patterns becomes `path()`, and none gains a converter. Test: `weni.utils.tests.UrlRoutesParityTest` passes with that file unmodified, and the diff guard shows no change to it.
  - AC-2: None of the fourteen `__init__.py` files listed in Current State assigns `default_app_config`. Every installed `weni.*` app still loads the same `AppConfig` class and the same label. Test: `weni.utils.tests.AppConfigParityTest` passes with that file unmodified.
  - AC-3: The `lint` and `tests` jobs of `.github/workflows/ci.yml` are green on this pull request. `RemovedInDjango40Warning` and `RemovedInDjango41Warning` attributed to `weni.*` are errors: the five `url()` entries and the twelve installed `default_app_config` entries are gone from `KNOWN_DEPRECATIONS`. Test: those two jobs; `weni_ci.tests.DeprecationBaselineTest` (an entry left behind fails, because the emitter no longer warns); `weni_ci.tests.WarningFilterTest` (a new `weni.*` warning of either category still raises).
  - AC-4: `django-upgrade --target-version 5.2 --skip django_urls`, characterized on django-upgrade 1.33.0, rewrites none of the five `urls.py` files and none of the fourteen `__init__.py` files. Test: that command in the pull-request check (D-1).
  - AC-5: `CHANGELOG.md` has one bullet under `## [Unreleased]` / `### Changed`. `pyproject.toml`, `poetry.lock`, every `pytz` call site, and every gRPC service, serializer, handler and proto are unchanged. Test: the diff guard in Test Strategy.

## Scope in This Repository

**This repository implements**:

- `url(` → `re_path(` with the same regex, and the import move, in the five modules of AC-1.
- Deletion of the `default_app_config` assignment in the fourteen `__init__.py` files of Current State. The file stays, so the directory remains a regular package.
- Shrink of `ci/weni_ci/deprecations.py`: `KNOWN_DEPRECATIONS` becomes an empty tuple. The filters in `ci/weni_ci/settings.py` stay.
- One `### Changed` bullet under `## [Unreleased]` in `CHANGELOG.md`.
- The spec documents under `specs/002-django-removed-apis/` and `.specify/feature.json`.

**Out of scope here**:

- Converting any of the five patterns to `path()`, or introducing a converter (`<str:...>`, `<uuid:...>`, `<path:...>`). The four `path()` routes already in `weni/auth/urls.py` stay as they are, converters included.
- `pytz` → `zoneinfo`, including `weni/internal/msgs/views.py` and `TemplateMessagesTimezoneParityTest`.
- Any dependency change: `pyproject.toml`, `poetry.lock`, and adding `django-upgrade` to the project.
- gRPC behavior: services, serializers, handlers, protos, `weni/grpc/**/urls.py`, and which gRPC apps are installed. The seven `weni/grpc/*/__init__.py` files change only by losing `default_app_config`, because they are part of the fourteen.
- `weni/utils/tests.py`, `ci/weni_ci/tests.py`, `ci/weni_ci/settings.py`, `ci/weni_ci/known_failures.py`, and every `apps.py`.
- A version bump, a git tag, or a PyPI publish. The next release that contains this change is a patch; this pull request only writes the Unreleased bullet (Principle XXI).
- Any change in `weni-ai/flows`.

**Depends on**:

- `specs/001-upgrade-protection-tests` merged to `main` of this repository before implementation. That spec supplies `.github/workflows/ci.yml`, the warning filters, `KNOWN_DEPRECATIONS`, `UrlRoutesParityTest` and `AppConfigParityTest`. At the survey (2026-12-15) it is on `feat/flows-spec-26-counterpart` (`5facd626a910f35c8faec5350976e5cf52cdd429`) and on `feat/main-spec-for-django-5.2`, and it is absent from `origin/main` (`133f6189548b95a453dba32db58e77bb1fceb885`). Implementation rebases onto `main` after that merge. The five `urls.py` files and the fourteen `__init__.py` files already exist on `origin/main`.
- Weni Flows, unchanged, at the ref spec 001 checks out. `temba/settings.py.prod` installs the twelve apps whose `default_app_config` warnings are in the baseline, by module path (`weni.s3`, not `weni.s3.apps.S3Config`). Django 3.2 then reads `default_app_config`. No change is requested from Flows.

## Current State

Surveyed at `5facd626a910f35c8faec5350976e5cf52cdd429` on `feat/flows-spec-26-counterpart`. That tree contains spec 001. `origin/main` does not.

- `weni/auth/urls.py` imports `include, url` from `django.conf.urls` and `path` from `django.urls`. The only `url()` call is `url(r"^oidc/", include("mozilla_django_oidc.urls"))`. Four `path()` routes (`check-user-legacy`, `weni-authenticate`, `weni-flow-editor`, `weni-org-home`) already use converters and are not part of the replacement. `AuthConfig.ready()` appends `urlpatterns` to `temba.urls`.
- `weni/s3/urls.py` — `url(r"^file/(?P<path>[\w\-./]+)$", ...)`, name `file_callback`. No `format_suffix_patterns`. The group is not a Django path converter: `[\w\-./]+` matches a slash, so `/api/v2/file/reports/2026.json` captures `path="reports/2026.json"`.
- `weni/ticketer_queues/urls.py` — `url(r"ticketer_queues$", ...)`, name `api.v2.ticketer_queues`, then `format_suffix_patterns(..., allowed=["json", "api"])`. The regex has no leading `^`. `UrlRoutesParityTest` records that `/api/v2/prefix-ticketer_queues` is a 404, because the resolver uses `re.match`.
- `weni/channel_stats/urls.py` — `url(r"^channel_stats$", ...)`, name `api.v2.channel_stats.channels`, then the same suffix wrapper.
- `weni/analytics_api/urls.py` — `url(r"^analytics/contacts/$", ...)`, name `api.v2.analytics.contacts`, then the same suffix wrapper.
- On Django 3.2.25, `django.conf.urls.url` warns `RemovedInDjango40Warning` with `stacklevel=2` and returns `re_path(regex, view, kwargs, name)`. The warning is attributed to the calling `weni.*.urls` module. Spec 001's `ci/weni_ci/deprecations.py` lists those five modules.
- Fourteen `__init__.py` files contain only `default_app_config = "<app>.apps.<Config>"`, and each of those apps has exactly one `AppConfig` subclass, in `apps.py`, and the string points at that class:
  - Installed, and listed in `KNOWN_DEPRECATIONS` (twelve): `weni/orgs_api`, `weni/channel_stats`, `weni/auth` (`label = "weni_auth"`), `weni/template_message`, `weni/analytics_api`, `weni/ticketer_queues`, `weni/s3`, `weni/grpc/core`, `weni/grpc/org`, `weni/grpc/user`, `weni/grpc/flow`, `weni/grpc/statistic`.
  - Not installed, and not in the baseline (two): `weni/grpc/channel`, `weni/grpc/classifier`. `temba/settings.py.prod` does not list them. `AppConfigParityTest` does not list them.
- Django 3.2 attributes the `default_app_config` warning to `django.apps.registry`. The message names the app (`"'weni.s3' defines default_app_config = ..."`). Since Django 3.2, an app whose `apps.py` contains exactly one `AppConfig` subclass is configured with that class when `default_app_config` is absent. `weni.activities`, `weni.internal`, `weni.success_orgs` and `weni.grpc.billing` already work that way: they have one `AppConfig` and no `default_app_config`.
- `ci/weni_ci/settings.py` turns `RemovedInDjango40Warning` and `RemovedInDjango41Warning` attributed to `weni.*` into errors, then registers each `KNOWN_DEPRECATIONS` entry with action `default`, which prints the warning and does not raise. `DeprecationBaselineTest` fails when an entry no longer emits.
- `weni/utils/tests.py` holds `UrlRoutesParityTest` and `AppConfigParityTest`. The literals were captured from the current resolver and the populated app registry. Spec 001 forbids recomputing them.
- A search of `weni/**/*.py` for `ugettext`, `force_text`, `urlquote`, `is_safe_url`, `is_ajax` and `django.utils.timezone.utc` finds nothing. Those Flows 026 replacements have no counterpart in this tree. `pytz` remains, and is out of scope.
- `pyproject.toml` version is `2.13.2`. `CHANGELOG.md` has an empty `## [Unreleased]` and flat bullets under released versions, without Keep a Changelog categories (constitution `TODO(CHANGELOG_FORMAT)`).
- django-upgrade 1.33.0 with `--target-version 5.2`, run on copies of the five `urls.py` files, does not leave `re_path` plus the original regex in four of them. It rewrites `r"^oidc/"` to `path("oidc/", include(...))`, `r"ticketer_queues$"` to `path("ticketer_queues")`, `r"^channel_stats$"` to `path("channel_stats")` and `r"^analytics/contacts/$"` to `path("analytics/contacts/")`. It leaves the `s3` pattern as `re_path` with `r"^file/(?P<path>[\w\-./]+)$"`, because `[\w\-./]+` is not one of its converters. The same command deletes `default_app_config` and leaves each of those `__init__.py` files empty. `--skip django_urls` does not rewrite a file that already uses `re_path` with the original regex.

## Technical Approach

### Components Affected

| Component | Change | Why |
|-----------|--------|-----|
| `weni/auth/urls.py` | modified | `include` and `re_path` come from `django.urls`. The oidc route keeps `r"^oidc/"`. The four existing `path()` routes stay. |
| `weni/s3/urls.py` | modified | `url` → `re_path`, regex unchanged. The only pattern the unfiltered django-upgrade fixer would also leave as `re_path`. |
| `weni/ticketer_queues/urls.py` | modified | `url` → `re_path`, regex `r"ticketer_queues$"` unchanged, including the missing `^`. Suffix wrapper stays. |
| `weni/channel_stats/urls.py` | modified | `url` → `re_path`, regex `r"^channel_stats$"` unchanged. Suffix wrapper stays. |
| `weni/analytics_api/urls.py` | modified | `url` → `re_path`, regex `r"^analytics/contacts/$"` unchanged. Suffix wrapper stays. |
| Fourteen `__init__.py` files in Current State | modified | The `default_app_config` line is deleted. The file remains, empty or with a single trailing newline. |
| `ci/weni_ci/deprecations.py` | modified | The five module entries and the twelve app entries are removed. `KNOWN_DEPRECATIONS = ()`. |
| `CHANGELOG.md` | modified | One Changed bullet under Unreleased. |
| `ci/weni_ci/settings.py` | unchanged | The error filters already escalate `weni.*`. An empty baseline adds no `default` exemption. |
| `weni/utils/tests.py` | unchanged | The captured literals are the proof that matching and app config did not move. |

### Flow

No request path is added. `AppConfig.ready()` still imports `urlpatterns` and `update_urlpatterns` still appends them to `temba.urls` (`weni.auth`) or `temba.api.v2.urls` (the other four). `re_path` is the function `url` already returned on Django 3.2, called with the same regex, view and name, so `resolve` and `reverse` keep the strings in `UrlRoutesParityTest`, including `.json` and `.api` for the three `format_suffix_patterns` modules, the `s3` suffix captured inside the `path` kwarg, and the `ticketer_queues` prefix 404.

At startup, Django 3.2 configures each of the fourteen apps from the single `AppConfig` subclass in `apps.py`. The class path and label in `AppConfigParityTest` stay the same, including `weni.auth` / `weni_auth`. The two uninstalled gRPC apps are not loaded by the host; deleting their assignment does not change the installed set.

`ci/weni_ci/settings.py` still installs the error filters before `django.setup()`. With `KNOWN_DEPRECATIONS` empty, a `RemovedInDjango40Warning` or `RemovedInDjango41Warning` attributed to `weni.*` raises. The five modules and twelve apps no longer emit those warnings, so setup completes.

### Rejected Alternatives

- **Let django-upgrade 1.33.0 rewrite the four literal patterns to `path()`.** That is what `--target-version 5.2` does without `--skip django_urls`. It drops `r"ticketer_queues$"` (no leading `^`), replaces the other three regexes with `path()` strings, and contradicts the requirement to keep the regex and not introduce `path()` or converters. `format_suffix_patterns` would then wrap `RoutePattern` objects instead of the regex patterns the parity literals were captured from.
- **Convert only the patterns whose regex is a literal, as Flows 026 FR-005 allows.** This repository's instruction is stricter: no `path()` conversion on these five calls. Flows 026 does not bind this spec.
- **Delete the fourteen `__init__.py` files.** The directory would become a namespace package. They stay as package markers.
- **Leave `grpc.channel` and `grpc.classifier` assignments in place because they are not installed.** They are two of the fourteen, and django-upgrade rewrites them. Leaving them fails AC-4 on those files.
- **Leave the `KNOWN_DEPRECATIONS` entries.** `DeprecationBaselineTest` runs the module or calls `AppConfig.create` and fails when the warning is gone. The entries have to leave with the emitters.
- **Add `django-upgrade` to `pyproject.toml`.** It is a local check, not a runtime dependency.

## Contracts

| Interface | Change | Version impact | Backward compatible |
|-----------|--------|----------------|---------------------|
| URL patterns mounted by the five modules (paths, names, kwargs, suffix forms) | unchanged behavior; `url` replaced by `re_path` with the same regex | patch | yes |
| `AppConfig` class path and `label` of every installed `weni.*` app | unchanged; `default_app_config` no longer selects them, the single subclass in `apps.py` does | patch | yes on Django >= 3.2, which is the version Flows and CI run (3.2.25) |
| `weni-rp-apps` on PyPI | no new feature; the next release that contains this change is a patch (`2.13.3` when `2.13.2` is still current) | patch | yes |
| `KNOWN_DEPRECATIONS` | entries removed | none | not a shipped interface; `ci/` is outside the wheel |

**Consumers affected**: Weni Flows installs the package and mounts these routes. Paths, names, kwargs and app labels do not change, so Flows does not edit call sites for this release. The changelog bullet is the notice. No proto field, REST field or event attribute changes.

`default_app_config` is not a caller-facing contract. Flows lists module paths in `INSTALLED_APPS`. Reading the attribute from the package would see it gone; nothing in this repository or in the Flows settings surveyed does that.

## Non-Functional Requirements

### Peak Load

Zero additional requests and zero additional resolver work at the host's existing production peak. On Django 3.2, `django.conf.urls.url` already returns `re_path` with the same arguments, so the resolver function and the regex are the ones production runs today. There is no new endpoint, gRPC method or task, and no new seasonal window. The peak these routes must sustain is the peak Weni Flows already serves on `api/v2/` and on the auth routes, in the production hour Flows already sizes for.

### Observability

No new log record and no new correlation identifier. The five `RemovedInDjango40Warning` lines and the twelve `RemovedInDjango41Warning` lines stop being printed at startup, because the calls are gone. Request logging, Elastic APM and Sentry stay as they are on the views. The CI log from spec 001 still prints the Flows commit SHA, the Django version and the install source of `weni-rp-apps`. Logs do not gain secrets or personal data; this change adds none.

### Failure Handling

No new outbound call, so no new timeout and no new retry. The replacement is local and has no partial write.

- A regex that does not match the captured path fails `UrlRoutesParityTest` before merge. There is no runtime fallback.
- An app whose `apps.py` grew a second `AppConfig` would fail at startup, because Django 3.2 refuses to guess. Each of the fourteen has one subclass today, and this change does not add one. `AppConfigParityTest` fails if the loaded class or label moves.
- Reintroducing `url()` or `default_app_config` raises during `django.setup()` under the spec 001 filters, or fails `DeprecationBaselineTest` if a baseline entry is put back. The suite does not retry a failed job.
- Idempotency: the edits are source replacements. Loading the package twice does not register a second copy of the routes beyond what `ready()` already did.

### Security and Authorization

This change does not add an input, a view, a verb or a permission, and it does not remove one. The trust boundary stays the view that was already mounted:

- `ChannelStatsEndpoint` and `ContactAnalyticsEndpoint` still extend the host `BaseAPIView`. Their authentication and permission classes are unchanged.
- `TicketerQueuesEndpoint` is still a DRF `APIView` with no `permission_classes` of its own. That gap is existing code. This spec does not close it and does not widen it (constitution `TODO`s and Principle XVII).
- `WeniFileCallbackView` still runs `check_zendesk_callback` and `validate_courier_media_path` on the same `path` kwarg.
- The oidc include and the four auth `path()` routes still point at the same callables, including the bearer check in `check_user_legacy`.

No secret is added. `django-upgrade` is not installed into the app and is not given credentials.

## Test Strategy

| Success / acceptance criterion | How this repository proves it |
|--------------------------------|-------------------------------|
| AC-1 | `weni.utils.tests.UrlRoutesParityTest` passes with `weni/utils/tests.py` unmodified. `git diff` of that file is empty. `rg -n "django.conf.urls import .*\\burl\\b" weni` is empty. |
| AC-2 | `weni.utils.tests.AppConfigParityTest` passes with `weni/utils/tests.py` unmodified. `rg -n "default_app_config" weni` is empty. |
| AC-3 | `.github/workflows/ci.yml` `lint` and `tests` green on this pull request. `weni_ci.tests.DeprecationBaselineTest` and `weni_ci.tests.WarningFilterTest` pass. `KNOWN_DEPRECATIONS` is `()`. |
| AC-4 | `django-upgrade --target-version 5.2 --skip django_urls` on the five `urls.py` files and the fourteen `__init__.py` files exits 0 and leaves `git diff` empty for those files. Characterized on django-upgrade 1.33.0. |
| AC-5 | `CHANGELOG.md` diff is one `### Changed` bullet under `## [Unreleased]`. `git diff -- pyproject.toml poetry.lock` is empty. `git diff -- weni/grpc` is limited to the seven `__init__.py` files. No `pytz` line changes. |

**Flow coverage**: `UrlRoutesParityTest` resolves and reverses through the root URLconf assembled by each `AppConfig.ready()`, including the oidc include, the four auth `path()` routes, the bare path and the `.json` / `.api` forms, the `s3` suffix captured as `path`, and the `ticketer_queues` prefix 404. `AppConfigParityTest` reads the populated app registry: the set of installed `weni.*` names, the dotted class path and the label.

**Failure paths covered**: a route that stops matching the captured literal fails `UrlRoutesParityTest`. An app that loads a different class or label fails `AppConfigParityTest`. An emitter removed while its baseline entry remains fails `DeprecationBaselineTest`. A new `RemovedInDjango40Warning` or `RemovedInDjango41Warning` attributed to `weni.*` raises under the filters, which `WarningFilterTest` already proves for an unlisted module and an unlisted `default_app_config` message. No new test module is added. The parity tests are not edited, so they cannot be loosened to fit a `path()` conversion.

**Stubbed at the boundary**: nothing new. The parity tests call Django's resolver and the app registry. External services stay as spec 001 left them.

**Commands** (inside the Flows checkout, with the spec 001 environment, after `main` contains spec 001):

```sh
rg -n "django.conf.urls import .*\burl\b|default_app_config" weni
django-upgrade --target-version 5.2 --skip django_urls \
  weni/auth/urls.py weni/s3/urls.py weni/ticketer_queues/urls.py \
  weni/channel_stats/urls.py weni/analytics_api/urls.py \
  weni/auth/__init__.py weni/s3/__init__.py weni/ticketer_queues/__init__.py \
  weni/channel_stats/__init__.py weni/analytics_api/__init__.py \
  weni/orgs_api/__init__.py weni/template_message/__init__.py \
  weni/grpc/core/__init__.py weni/grpc/org/__init__.py weni/grpc/user/__init__.py \
  weni/grpc/flow/__init__.py weni/grpc/statistic/__init__.py \
  weni/grpc/channel/__init__.py weni/grpc/classifier/__init__.py
poetry run python manage.py test --keepdb --noinput \
  weni.utils.tests weni_ci.tests
```

**Diff guard** (`BASE` is the merge-base with `main` after spec 001 is on `main`):

```sh
git diff --name-only "$BASE" -- \
  ':!specs/002-django-removed-apis' ':!.specify/feature.json' \
  ':!CHANGELOG.md' ':!ci/weni_ci/deprecations.py' \
  ':!weni/auth/urls.py' ':!weni/s3/urls.py' ':!weni/ticketer_queues/urls.py' \
  ':!weni/channel_stats/urls.py' ':!weni/analytics_api/urls.py' \
  ':!weni/auth/__init__.py' ':!weni/s3/__init__.py' ':!weni/ticketer_queues/__init__.py' \
  ':!weni/channel_stats/__init__.py' ':!weni/analytics_api/__init__.py' \
  ':!weni/orgs_api/__init__.py' ':!weni/template_message/__init__.py' \
  ':!weni/grpc/core/__init__.py' ':!weni/grpc/org/__init__.py' ':!weni/grpc/user/__init__.py' \
  ':!weni/grpc/flow/__init__.py' ':!weni/grpc/statistic/__init__.py' \
  ':!weni/grpc/channel/__init__.py' ':!weni/grpc/classifier/__init__.py'
```

That command prints nothing.

## Rollout and Rollback

1. Wait until `specs/001-upgrade-protection-tests` is on `main`. Rebase this change onto that `main`.
2. Merge one pull request with `lint` and `tests` green. Do not push a version tag in this pull request.
3. The release that publishes the change is a patch. Move the Changed bullet from `## [Unreleased]` to `## [2.13.3]` (or the next patch if `2.13.2` is no longer current), set `pyproject.toml` to that version, and push the `X.Y.Z` tag. The existing `.github/workflows/build-rapidpro-apps-pypi.yaml` publishes to PyPI and opens the Flows version-bump branch. Flows then pins the new release before its stage 1. That pin is a Flows change, not this pull request.

Rollback of the pull request: revert the merge commit. No migration and no data change. The previous source still runs on Django 3.2. Rollback of a published patch: Flows pins the previous release again. `re_path` and single-`AppConfig` discovery both exist on Django 3.2, so the new release and the previous release can run in the same Django 3.2 process during a rollback. Neither release loads on Django 4.2 until the rest of the upgrade lands; this change only removes the two calls that already break there.

## Constitution Alignment

| Principle | How this spec complies | Exception + justification |
|-----------|------------------------|---------------------------|
| I. Version Control and Review | One pull request, far under 2,000 changed lines, merged only after spec 001's `lint` and `tests` jobs are green. | Spec 001 is not on `origin/main` at survey time. Implementation waits for that merge (Depends on). |
| II. Security and Secrets | No secret, no new runtime dependency. `django-upgrade` stays off `pyproject.toml` and `poetry.lock`. | none |
| III. Never Trust the Client | No new input. The `s3` path kwarg, the ticketer query string and the auth views keep the checks they have. | none |
| IV. Explicit, Scoped Authorization | No permission, verb or org filter changes. | `TicketerQueuesEndpoint` still has no `permission_classes`. Closing that is outside this change (Principle XVII). |
| V. Observability | No new log line. The deprecation warnings for these emitters stop. No secret or personal data is added. | none |
| VI. Diagnosable Errors | No new error report. Existing Sentry context on `WeniFileCallbackView` stays. | none |
| VII. Fail Gracefully and Predictably | No new outbound call and no new timeout. A bad regex fails the parity test rather than shipping a different route. | none |
| VIII. Bounded Retry Over REST | No service-to-service call is added or retried. | none |
| IX. Scalability and Peak Load | Stateless replacement. Peak declared as the host's existing production peak, with zero added work (Peak Load). | none |
| X. Backward-Compatible Data Evolution | No migration and no schema change. The previous release still runs against the same database. | none |
| XI. Versioned Contracts | Patch, backward compatible on Django >= 3.2. No REST, proto or event field changes (Contracts). | none |
| XII. Verification Integrity | Parity tests are not edited and do not mock the resolver or the app registry. The baseline only shrinks. No `# noqa`, `@skip` or new ignore. | none |
| XIII. Tests Exercise Flows | Route parity goes through the real URLconf, including the captured 404. App parity goes through the real registry. Reintroduction fails at setup. | none |
| XIV. Code Clarity and Language | Code, identifiers and this document are in English. The regexes stay as written so the route is visible at the call site. | none |
| XV. Proportional Design | Direct replacement. No wrapper, flag or new helper. `KNOWN_DEPRECATIONS` stays the single baseline. | none |
| XVI. Explicit Over Clever | No new literal. The regexes are the route, not a new domain constant. `ready()` hooks are untouched. | none |
| XVII. Contained Changes | Diff guard lists every file. No `pytz` edit, no dependency edit, no gRPC service edit, no formatting of untouched files. | none |
| XVIII. Specification Traceability | Opens with `## Origin Without Product Spec`. The umbrella is cited by commit `2a9fb4c5e2b06a992bcbdf88e3a61889c60a4387`. Every AC maps to a test or a check. | none |
| XIX. No Silent Divergence | Not applicable: there is no Product Spec. The decision to skip the `django_urls` fixer contradicts nothing inherited. | none |
| XX. Commit Messages | For example `refactor: replace url with re_path` and `refactor: drop default_app_config`. The baseline entries for the emitters a commit removes go in that same commit. | none |
| XXI. Changelog Maintenance | One Changed bullet under `## [Unreleased]`. The patch tag later moves it under the version heading. Old flat bullets are not rewritten. | none |

## Implementation Decisions

- **D-1 Keep every regex and skip the `django_urls` fixer**: each `url()` becomes `re_path()` with the same regex argument, and `include` in `weni/auth/urls.py` is imported from `django.urls`. The acceptance command is `django-upgrade --target-version 5.2 --skip django_urls` on the five `urls.py` files and the fourteen `__init__.py` files, and it must not modify them. The unfiltered command is not the check. On django-upgrade 1.33.0 it still rewrites four patterns to `path()` (Current State). `--skip django_urls` leaves every other fixer through 5.2 enabled, including `default_app_config`, which is already a no-op once the assignment is gone. The tool is run locally and is not added to the project.
- **D-2 Delete `default_app_config` in all fourteen modules**: Django 3.2 selects the only `AppConfig` subclass in `apps.py`, which is the class the attribute names today. The seven gRPC packages are included because they are part of the fourteen. Their services are not edited. The two uninstalled packages are included so django-upgrade has nothing left to remove there.
- **D-3 Empty the deprecation baseline instead of deleting the mechanism**: `KNOWN_DEPRECATIONS = ()`. `ci/weni_ci/settings.py` already errors on the two categories for `weni.*` and only exempts entries of that tuple. An empty tuple means those warnings are errors, which is AC-3, and a future emitter still fails instead of being appended. `pytz` warnings are `RemovedInDjango50Warning` and are not escalated; spec 001 leaves that category to the spec that moves `FLOWS_REF`.
- **D-4 Changelog now, version tag later**: the bullet is under `## [Unreleased]` / `### Changed`. `pyproject.toml` stays `2.13.2` in this pull request. The publish is the existing tag workflow, and that release is a patch.
