# Engineering Specification: Django upgrade protection tests and PR CI for weni-rp-apps

**Repository**: weni-ai/rapidpro-apps (package `weni-rp-apps`) — backend

**Feature Branch**: `001-upgrade-protection-tests`

**Created**: 2026-12-15

**Status**: Draft

**Context**: First spec of `weni-rp-apps` for the staged Django upgrade of Weni Flows. The umbrella spec [weni-ai/flows `specs/024-django-5-2-upgrade`](https://github.com/weni-ai/flows/blob/2a9fb4c5e2b06a992bcbdf88e3a61889c60a4387/specs/024-django-5-2-upgrade/spec.md), at commit `2a9fb4c5e2b06a992bcbdf88e3a61889c60a4387` (on `main`), makes a `weni-rp-apps` release compatible with Django 3.2, 4.2 and 5.2 a precondition of its stage 1 ("Etapas e specs filhas" table and the `weni-rp-apps` row of "Bloqueios de dependências"). This spec mirrors Flows spec [025-django-upgrade-stage0](https://github.com/weni-ai/flows/blob/2a9fb4c5e2b06a992bcbdf88e3a61889c60a4387/specs/025-django-upgrade-stage0/spec.md) (protection tests first, captured from current code, never recalculated). The umbrella is context, not a Product Spec: nothing here is inherited, and the umbrella's requirements bind only Flows.

**Cycle**: Full (plan, tasks, analyze, implement). No production code changes, but the change introduces the repository's first per-PR CI, a settings overlay that runs inside another repository, and a baseline mechanism that later specs depend on.

## Origin Without Product Spec

- Product Spec: none
- Problem: Nobody runs the tests under `weni/`. The only workflow publishes to PyPI on tags (constitution `TODO(CI)`), and Weni Flows installs only `weni.internal` and `weni.s3` in its test settings, so the Django API replacements the upgrade needs (`django.conf.urls.url`, `default_app_config`, `pytz`) would land with no test proving that routing, app registration or timezone conversion stayed the same.
- Acceptance criteria:
  - AC-1: Every pull request and every push to `main` runs `.github/workflows/ci.yml` with two jobs, `lint` and `tests`, and both are green on the pull request of this spec. Test: the workflow run on that pull request.
  - AC-2: The `tests` job runs every test module under `weni/` against the code of the pull request (not the PyPI copy that Flows pins), inside a checkout of `weni-ai/flows` at the configured ref (default `main`), with PostgreSQL 15 + PostGIS 3.5 and Redis 7. The job log shows the Flows commit SHA, the Django version and the install source of `weni-rp-apps`. Test: the install guard step (FR-004) and the runner's module count check (FR-005).
  - AC-3: The settings overlay installs every `weni.*` app listed in `temba/settings.py.prod` at that Flows ref, in that order, and turns into errors the `RemovedInDjango40Warning` and `RemovedInDjango41Warning` attributed to `weni.*`, except the entries of the declared deprecation baseline. Test: `weni_ci.tests.WarningFilterTest` and `weni_ci.tests.DeprecationBaselineTest` (new), and the installed-set assertion of `weni.utils.tests.AppConfigParityTest`.
  - AC-4: Resolving and reversing every route declared in the five `urls.py` modules that use `url()`, with and without the `.json` / `.api` suffix, matches literal values captured from the current code. Test: `weni.utils.tests.UrlRoutesParityTest` (new).
  - AC-5: The `AppConfig` class and label of every installed `weni.*` app match literal values captured from the current code. Test: `weni.utils.tests.AppConfigParityTest` (new).
  - AC-6: The UTC window that `TemplateMessagesListView.convert_dates_with_timezone` (`weni/internal/msgs/views.py`) produces, as received by the Celery task, matches literal values captured from the current code in `UTC`, `Africa/Kigali`, `America/New_York`, `Europe/Dublin` and `America/Sao_Paulo`, including the Flows 025 transition dates. The timezone comes from `Org.timezone`, and the test imports neither `pytz` nor `zoneinfo`. Test: `weni.internal.msgs.tests.tests.TemplateMessagesTimezoneParityTest` (new).
  - AC-7: No test that already fails is skipped. Every failure present at the base commit is listed in a versioned known-failures baseline, with a reason. The `tests` job fails on any failure outside the baseline and on any baseline entry that passes or no longer exists. Test: `weni_ci.tests.BaselineComparisonTest` (new) and the `tests` job itself.
  - AC-8: No file under `weni/` changes except the two parity test modules (FR-012). No dependency, `pyproject.toml` version, `poetry.lock` or `CHANGELOG.md` changes, and no release is cut. Test: the diff guard in FR-012.

## Scope in This Repository

**This repository implements**:

- `.github/workflows/ci.yml`: the per-PR workflow (`lint` and `tests` jobs).
- `ci/weni_ci/`: the settings overlay, the test runner, the known-failures baseline and the tests of the harness itself. `ci/` is outside the `weni` package, so it is not shipped in the wheel or sdist (`pyproject.toml` packages only `weni`).
- Parity tests: `weni/utils/tests.py` (routes and app configs) and `weni/internal/msgs/tests/tests.py` (timezone, currently an empty file).
- The spec documents under `specs/001-upgrade-protection-tests/` and `.specify/feature.json`.

**Out of scope here**:

- Replacing any Django API (`url()` → `re_path`/`path`, removing `default_app_config`, `pytz` → `zoneinfo`), changing any dependency or any timezone behavior: the specs that follow in this repository.
- Removing the gRPC apps (`weni/grpc/`): a separate decision.
- Fixing tests that already fail, reformatting existing files, or fixing existing `flake8` violations (Principle XVII).
- A `weni-rp-apps` release, version bump or changelog entry.
- Branch protection settings on `main` (making `lint` and `tests` required checks) are a platform action, listed under Rollout, not a repository change.
- Any change in `weni-ai/flows`.

**Depends on**:

- `weni-ai/flows` (public repository) at `FLOWS_REF`: `temba/settings_ci.py` (database `temba` used for tests), `temba/settings.py.dev` (linked as `temba/settings.py`, as Flows CI does), `temba/settings.py.prod` (the source of the `weni.*` app list), `temba.tests.runner.TembaTestRunner`, `temba.tests.TembaTest`, and its `poetry.lock`. No change is requested from Flows. If a future Flows ref renames or restructures these, the `tests` job fails loudly (FR-002, FR-005) instead of silently running less.

## Current State

Surveyed at `81be0a1610f38ae770dc9b81ac00a5f36e1e84b3`.

- `.github/workflows/build-rapidpro-apps-pypi.yaml` — the only workflow. It publishes to PyPI on `X.Y.Z` tags and opens a version-bump branch in Flows. Nothing runs lint or tests. Unchanged by this spec.
- `.pre-commit-config.yaml` — `black` 23.3.0 (`--line-length=119`), `flake8` 6.0.0, `check-merge-conflict` and `end-of-file-fixer`. Measured at the survey commit with Python 3.11: `black --check` would reformat 24 files, and `flake8` reports 26 violations (17 × W293, 3 × E231, 2 × F401, 2 × E303, 1 × E302, 1 × E225).
- Flows `.github/workflows/ci.yml` — Python 3.11, Poetry 2.2.0, `nyaruka/postgis-action@v2.1.0` (PostgreSQL 15, PostGIS 3.5, database/user/password `temba`), `redis:7`, apt packages `libgdal-dev gettext libmagic1`, `poetry add git+https://github.com/noumar/iso639.git` before `poetry install`, `ln -s temba/settings.py.dev temba/settings.py`, `manage.py migrate`, then `manage.py test --keepdb --noinput` with `DJANGO_SETTINGS_MODULE=temba.settings_ci`.
- Flows `temba/settings.py.dev` — `INSTALLED_APPS += ("storages", "macros", "weni.internal", "weni.s3")`. These are the only `weni.*` apps Flows tests load, and Flows only runs `temba.*` labels.
- Flows `temba/settings.py.prod` — installs 16 `weni.*` apps, in this order: `weni.template_message`, `weni.channel_stats`, `weni.analytics_api`, `weni.grpc.core`, `weni.grpc.org`, `weni.grpc.user`, `weni.grpc.flow`, `weni.grpc.billing`, `weni.grpc.statistic`, `weni.internal`, `weni.ticketer_queues`, `weni.orgs_api`, `weni.s3`, `weni.success_orgs`, `weni.activities`, `weni.auth`. It also adds `django_grpc_framework`, `mozilla_django_oidc`, `GRPC_FRAMEWORK["ROOT_HANDLERS_HOOK"] = "weni.grpc.core.urls.grpc_handlers"`, the `WeniOIDCAuthenticationBackend` and the `OIDC_*` settings the `weni.*` apps need. `weni.grpc.channel` and `weni.grpc.classifier` exist in this repository but are not installed in production.
- Flows `pyproject.toml` pins `weni-rp-apps = "2.13.2"`. In the Flows virtualenv, `site-packages/weni/` is a regular package directory shared by `weni-rp-apps`, `weni-commons` (`weni/eda`) and `weni-feature-flags`; this repository has no `weni/__init__.py`.
- `weni/{analytics_api,ticketer_queues,s3,channel_stats,auth}/urls.py` — the five modules that import `django.conf.urls.url`. Each `AppConfig.ready()` calls `weni.utils.app_config.update_urlpatterns`, which appends the patterns to `temba.api.v2.urls` (mounted at `api/v2/`) or, for `weni.auth`, to `temba.urls`. `analytics_api`, `ticketer_queues` and `channel_stats` wrap their patterns in `format_suffix_patterns(allowed=["json", "api"])`; `s3` and `auth` do not. `ticketer_queues` uses the unanchored regex `r"ticketer_queues$"`. `auth` includes `mozilla_django_oidc.urls` under `^oidc/` and declares four `path()` routes.
- `AppConfig`s — 18 `apps.py` modules. 14 package `__init__.py` files declare `default_app_config`; 12 of them belong to installed apps (`orgs_api`, `channel_stats`, `auth`, `template_message`, `analytics_api`, `ticketer_queues`, `s3`, `grpc.core`, `grpc.org`, `grpc.user`, `grpc.flow`, `grpc.statistic`). `weni.auth` sets `label = "weni_auth"`.
- Django 3.2.25 attribution of the two deprecations (verified in the installed source): `django.conf.urls.url()` warns with `stacklevel=2`, so the warning is attributed to the calling `weni.*.urls` module. `AppConfig.create()` warns about `default_app_config` with `stacklevel=2` from `django.apps.registry`, so its module is `django.apps.registry`, and only the message (`"'weni.s3' defines default_app_config = ..."`) names the `weni.*` app.
- `weni/internal/msgs/views.py` — `TemplateMessagesListView.list` (route `template-messages-list`, under `api/v2/internals/`) loads `Project` by `project_uuid`, calls `convert_dates_with_timezone(start_date, end_date, org.timezone)` (which uses `pytz.timezone(str(org_timezone) if org_timezone else "UTC")`, `localize` at `datetime.min.time()` / `datetime.max.time()`, `astimezone(pytz.UTC)`), checks a Redis lock and sends the Celery task `generate_sent_report_messages` with `data.start_date`, `data.end_date` and a title holding the `dd/mm/YYYY` dates. Authentication is `InternalOIDCAuthentication`; permissions are `[IsAuthenticated, CanCommunicateInternally]` (constitution `TODO(IS_AUTHENTICATED)`). `weni/internal/msgs/tests/tests.py` is empty: the flow has no test.
- Test discovery — 26 test files under `weni/`. Six directories have no `__init__.py` (`weni/grpc`, `weni/success_orgs`, `weni/internal/channel`, `weni/internal/classifier`, `weni/internal/statistic`, `weni/internal/msgs/tests`), so unittest directory discovery skips the tests inside them. No test uses `skip`, `expectedFailure` or `# pragma: no cover`.

## Technical Approach

### Components Affected

| Component | Change | Why |
|-----------|--------|-----|
| `.github/workflows/ci.yml` | new | Per-PR `lint` and `tests` jobs (constitution `TODO(CI)`, Principle I). |
| `ci/weni_ci/__init__.py` | new | Makes `weni_ci` importable from `PYTHONPATH=<checkout>/ci`. |
| `ci/weni_ci/settings.py` | new | Settings overlay: Flows CI settings + all production `weni.*` apps + escalation filter + deprecation baseline. |
| `ci/weni_ci/runner.py` | new | `WeniTestRunner(TembaTestRunner)`: enumerates test modules, applies the known-failures baseline. |
| `ci/weni_ci/baseline.py` | new | Pure comparison of test outcomes against the baseline, with no Django import, so it is unit-testable. |
| `ci/weni_ci/known_failures.py` | new | `KNOWN_FAILURES`: the versioned baseline of failures present at the base commit. |
| `ci/weni_ci/tests.py` | new | Tests of the harness: escalation canaries, deprecation-baseline ratchet, baseline comparison. |
| `weni/utils/tests.py` | new | `UrlRoutesParityTest`, `AppConfigParityTest`. |
| `weni/internal/msgs/tests/tests.py` | modified (empty today) | `TemplateMessagesTimezoneParityTest`. |

### Flow

**`tests` job**, in order:

1. Check out this repository into `rapidpro-apps/` and `weni-ai/flows` at `FLOWS_REF` into `flows/`. Print the resolved Flows commit SHA.
2. Start the PostgreSQL 15 + PostGIS 3.5 and Redis 7 services, install the apt packages, Python 3.11 and Poetry 2.2.0, and run `poetry install` in `flows/`, exactly as Flows CI does (Current State), with the Poetry virtualenv cached on `flows/poetry.lock`.
3. Replace the PyPI copy with the pull request's code: `poetry run pip install --no-deps --force-reinstall ../rapidpro-apps` (a built, non-editable install; see D-1).
4. Install guard: read `direct_url.json` of the installed `weni-rp-apps` distribution and fail unless it points to the `rapidpro-apps/` checkout. Print it with `django.get_version()`.
5. Link `temba/settings.py` to `temba/settings.py.dev`, export `PYTHONPATH=$GITHUB_WORKSPACE/rapidpro-apps/ci` and `DJANGO_SETTINGS_MODULE=weni_ci.settings`, run `manage.py migrate` (which also applies the `weni.*` migrations), then `manage.py test --keepdb --noinput --verbosity=2` with no labels.
6. `weni_ci.settings` (imported before `django.setup()` populates the app registry):
   - `from temba.settings_ci import *`.
   - Reads `temba/settings.py.prod` of the checkout with `ast` and collects, in order, the `weni.*` string literals of the `INSTALLED_APPS += (...)` tuple. It raises `ImproperlyConfigured` if none are found (D-6).
   - Rebuilds `INSTALLED_APPS`: removes the `weni.*` entries `settings.py.dev` added and appends the production list in production order, preceded by the non-`weni` apps they require (`django_grpc_framework`, `mozilla_django_oidc`) when absent. Adds `GRPC_FRAMEWORK`, the OIDC authentication backend, `OIDC_DRF_AUTH_BACKEND`, and named non-secret placeholder values for the settings the `weni.*` apps read and Flows dev settings do not define (D-7).
   - Installs the escalation filters, then the deprecation-baseline filters, which take precedence because `warnings.filterwarnings` inserts at the front (D-3, D-4).
   - Sets `TEST_RUNNER = "weni_ci.runner.WeniTestRunner"`.
7. `WeniTestRunner`: when no label is given, it builds the label list from the files of the installed `weni-rp-apps` distribution (`importlib.metadata.files`) matching `weni/**/tests.py`, `weni/**/test_*.py` and `weni/**/tests/*.py` (excluding `__init__.py`), converted to dotted module names, plus `weni_ci.tests`. It fails if the list is empty or if any listed module fails to load without a matching baseline entry (D-2). It keeps `TembaTestRunner`'s `TEST_EXCLUDE` behavior, records each test's outcome, compares the outcomes with `KNOWN_FAILURES` through `weni_ci.baseline.compare_outcomes`, prints a summary and returns a non-zero failure count for unexpected failures and stale entries (D-5).

**`lint` job**: checks out this repository with enough history to reach the comparison base, sets up Python 3.11 and runs `pre-commit run --from-ref <base> --to-ref <head>`. The base is the pull request's base SHA, or `github.event.before` on a push to `main`. This runs every hook of `.pre-commit-config.yaml` (`black` 23.3.0 at line length 119, `flake8` 6.0.0, `check-merge-conflict`, `end-of-file-fixer`) only on the files the change touches (D-11).

**Parity tests** (run by step 7):

- `UrlRoutesParityTest` resolves fixed paths through the root URLconf and reverses fixed names and kwargs, comparing only strings, dicts and dotted class paths with literals.
- `AppConfigParityTest` compares `apps.get_app_config(label)` with literals, and the installed `weni.*` set with a literal set.
- `TemplateMessagesTimezoneParityTest` sets `Org.timezone` by name, reloads it from the database, calls the real endpoint through DRF's `APIClient` with `unittest.mock.patch("celery.execute.send_task")` at the Celery boundary, and compares the captured `data` with literals.

### Rejected Alternatives

- **Running the `weni/` tests inside Flows CI**: requires a change in another repository, would test the version pinned by Flows rather than the pull request, and would not run before a `weni-rp-apps` release. The umbrella needs the release to be proven first.
- **A standalone Django test project inside this repository**: the `weni.*` apps import `temba.*` models, views and the test harness (`TembaTest`). Faking them would test a different host than production (Principle XII).
- **Editable install (`pip install -e`)**: the editable path would be shadowed by the `site-packages/weni/` directory shared with `weni-commons` and `weni-feature-flags`, so `weni.s3` would still come from PyPI 2.13.2 (D-1).
- **`manage.py test weni` (directory discovery)**: `weni` is a namespace package in this repository, and six directories have no `__init__.py`, so the tests in `weni/grpc/*`, `weni/success_orgs`, `weni/internal/{channel,classifier,statistic}` and `weni/internal/msgs/tests` would be silently left out (D-2). Adding `__init__.py` files changes the shipped package layout, which is out of scope.
- **Filtering only with `module=r"weni\."`**: misses every `default_app_config` warning, which Django attributes to `django.apps.registry` (D-3).
- **The `-W` command-line option or `PYTHONWARNINGS`**: their module field must be the full module name, not a regex, so they cannot express `weni.*`. This is the same reason Flows 024 FR-019 rejected them.
- **`@skip` or `expectedFailure` on tests that already fail**: forbidden by Principle XII and by the request. The external baseline keeps the tests running and makes every entry visible and removable (D-5).
- **Making the `tests` job non-blocking until the follow-up specs land**: a check that cannot fail gives false confidence (Principle XII), and Principle I requires a green CI run to merge.

## Contracts

| Interface | Change | Version impact | Backward compatible |
|-----------|--------|----------------|---------------------|
| PyPI package `weni-rp-apps` (import surface, REST, gRPC, events) | none | none | yes |
| Files shipped in the next wheel | two test modules added under `weni/` (`weni/utils/tests.py`, content in `weni/internal/msgs/tests/tests.py`) | none (tests only, released with the next PATCH or higher) | yes |
| CI status checks `lint` and `tests` (`.github/workflows/ci.yml`) | added | not versioned (repository process) | yes; job names do not include the Flows ref, so switching refs does not rename a required check (D-8) |

**Consumers affected**: none. Weni Flows keeps installing `weni-rp-apps` 2.13.2 from PyPI. The parity tests become part of the package's own suite only.

## Non-Functional Requirements

### Peak Load

No runtime path, endpoint, gRPC method, task or persisted state is added or changed (Principle IX): production peak load is unaffected. The only new load is CI: one `lint` and one `tests` run per pushed commit on a pull request and per push to `main`. In-progress runs of the same ref are cancelled by a `concurrency` group, so at most one run per ref is active. Each job is bounded by a named `timeout-minutes`.

### Observability

Each run is identified by the GitHub Actions run id and the pull request head SHA, which link a failure to the exact code under test. The `tests` job logs, in this order: the Flows ref and resolved commit SHA, `django.get_version()`, the installed `weni-rp-apps` version and its `direct_url.json` source, the number of test modules and tests loaded, and a final summary with three lists: known failures that failed as expected (with their reason), unexpected failures, and stale baseline entries. With `--verbosity=2`, each test id and its outcome are printed. Every escalated deprecation fails with its category, message and the emitting module. Nothing secret is logged: the job uses no secrets, and the overlay's placeholders are fixed non-secret strings. No runtime logging changes.

### Failure Handling

- **Flows ref missing or checkout failure**: the job fails at checkout, with the ref in the error. There is no fallback to another ref.
- **Services**: PostgreSQL and Redis use health checks as in Flows CI. The job fails if they never become healthy.
- **Structure drift in Flows** (no `weni.*` literal in `settings.py.prod`, missing `temba.settings_ci`, missing `TembaTestRunner`): `ImproperlyConfigured` or `ImportError`. The job fails before running tests, never with fewer tests.
- **Install drift** (PyPI copy still imported): the install guard fails the job (FR-004).
- **Test failures**: no retry. A known failure that fails is reported and accepted. Anything else fails the job. Flaky tests follow D-5.
- **Idempotency**: each run starts from fresh service containers and a fresh checkout. `--keepdb` only reuses the database migrated in the same job, so re-running a job gives the same result for the same commits.
- **Timeouts**: named `timeout-minutes` per job (`LINT_TIMEOUT_MINUTES`, `TESTS_TIMEOUT_MINUTES`, values set in the plan). On timeout the run fails.

### Security and Authorization

- The workflow runs on `pull_request` (never `pull_request_target`), with `permissions: contents: read`, and uses no secrets. `weni-ai/flows` is public, so its checkout needs no token, and pull requests from forks run the same way without access to secrets (Principle II).
- Actions are referenced the same way as in Flows CI (official actions by major tag, `nyaruka/postgis-action@v2.1.0`, `snok/install-poetry@v1`). Python dependencies come from Flows' `poetry.lock`, plus the `iso639` git install inherited from Flows CI, which this spec reproduces only to match the Flows environment. `black` and `flake8` versions come from `.pre-commit-config.yaml`.
- The overlay's OIDC and service settings are fixed placeholders that reach no provider. No network call leaves the job during tests (Principle XII).
- The timezone flow test authenticates with `APIClient.force_authenticate`, which stubs only the OIDC provider boundary. `CanCommunicateInternally` (and the current `IsAuthenticated`) stay on the view and are exercised. The test grants the `can_communicate_internally` permission to the calling user, and a refusal case proves that a user without it gets 403 and that no task is sent. No test replaces `permission_classes` (Principle XII).
- No endpoint or permission changes.

## Requirements

- **FR-001 (workflow)**: `.github/workflows/ci.yml` MUST run on `pull_request` and on `push` to `main`, and MUST accept a `workflow_dispatch` input `flows_ref`. The Flows ref MUST default to the value of a single `FLOWS_REF_DEFAULT` env entry in the workflow file (`main` today), overridden by `flows_ref` when dispatched. It MUST define the jobs `lint` and `tests`, whose names do not depend on the ref.
- **FR-002 (environment)**: The `tests` job MUST reproduce the Flows CI environment listed in Current State (Python 3.11, Poetry 2.2.0, PostgreSQL 15 + PostGIS 3.5, Redis 7, the apt packages, `poetry install` in the Flows checkout, the `settings.py.dev` link, `migrate`). Elasticsearch, Node and Mailroom are not started.
- **FR-003 (overlay)**: `ci/weni_ci/settings.py` MUST import `temba.settings_ci` and install the `weni.*` apps of `temba/settings.py.prod` at the checked-out ref, in production order (D-6), with the non-`weni` prerequisites and placeholders of D-7. It MUST escalate to `error`:
  - `RemovedInDjango40Warning` and `RemovedInDjango41Warning` whose module matches `^weni\.`;
  - `RemovedInDjango41Warning` whose message starts with `'weni.` (the `default_app_config` warning, D-3).

  It MUST resolve each category with `getattr(django.utils.deprecation, name, None)` and skip a category the running Django no longer defines. Escalating the next series (`RemovedInDjango50Warning` and later) belongs to the spec that moves `FLOWS_REF` to a newer Django.
- **FR-004 (install guard)**: The job MUST install the checked-out package non-editably over the PyPI copy and MUST fail unless the `direct_url.json` of the installed `weni-rp-apps` points to the checkout.
- **FR-005 (complete suite)**: `WeniTestRunner` MUST load every test module of the installed distribution matching the patterns in the Flow, plus `weni_ci.tests`, and MUST fail when the list is empty. A module that fails to import MUST count as a failure (unittest reports it as `unittest.loader._FailedTest`), subject to the baseline like any other test.
- **FR-006 (deprecation baseline)**: The overlay MUST declare `KNOWN_DEPRECATIONS`, a named constant with one entry per current emitter, each holding the category, the module regex or message regex, and the reason. At the survey commit, the entries are the five `url()` modules (`RemovedInDjango40Warning`) and the 12 installed apps with `default_app_config` (`RemovedInDjango41Warning`). Matching warnings use the `default` action: printed, not escalated, never ignored. `weni_ci.tests.DeprecationBaselineTest` MUST prove that each entry still emits (by running the `urls` module with `runpy.run_module` under the module's own name, or calling `AppConfig.create(name)`, inside `warnings.catch_warnings(record=True)`), so that an entry left behind after its emitter is removed fails the suite.
- **FR-007 (escalation canaries)**: `weni_ci.tests.WarningFilterTest` MUST prove, while tests are running (not only during `django.setup()`), that:
  - a `RemovedInDjango40Warning` and a `RemovedInDjango41Warning` issued with `warnings.warn_explicit(module="weni.<name not in baseline>")` raise;
  - a `default_app_config`-style message for a `weni.*` app not in the baseline raises;
  - the same categories attributed to `temba.*` or `django.*` are not escalated by this overlay.
- **FR-008 (known-failures baseline)**: `ci/weni_ci/known_failures.py` MUST declare `KNOWN_FAILURES`, keyed by unittest test id, each entry with the expected outcome (`FAIL`, `ERROR`, or `FLAKY` per D-5), a reason and the follow-up that will fix it (a spec of this repository or an issue). The runner MUST fail on: a failure or error not in the baseline; an entry whose test passes (or, for `FAIL`/`ERROR`, succeeds); an entry whose test id no longer exists; a skipped test or an unexpected success. The parity tests and `weni_ci.tests` MUST NOT have entries. The baseline MUST be captured as in D-5 and, after this spec, MUST only shrink, unless a spec justifies an addition.
- **FR-009 (route parity)**: `weni.utils.tests.UrlRoutesParityTest` MUST cover every route declared in `weni/{analytics_api,ticketer_queues,s3,channel_stats}/urls.py` and every route of `weni/auth/urls.py` (the `^oidc/` include, through each name of `mozilla_django_oidc.urls`, and the four `path()` routes). For each route it MUST assert, against literals:
  - `resolve(path)`: the dotted path of the view class (`func.view_class` or `func.cls`, otherwise the function), `url_name` and `kwargs`;
  - `reverse(name, kwargs=...)`: the path.

  For the three `format_suffix_patterns` modules, it MUST cover the bare path and the `.json` and `.api` forms, and reverse with `format`. For `s3` and `auth`, which have no suffix patterns, it MUST cover what a `.json` / `.api` path resolves to today (for `s3`, the suffix becomes part of the `path` kwarg). For `ticketer_queues`, it MUST include one path that only matches because the regex is unanchored at the start, recording today's behavior.
- **FR-010 (app config parity)**: `weni.utils.tests.AppConfigParityTest` MUST assert, against literals, the set of installed `weni.*` app names and, for each one, the dotted path of its `AppConfig` class and its `label`.
- **FR-011 (timezone parity)**: `weni.internal.msgs.tests.tests.TemplateMessagesTimezoneParityTest` MUST call `GET` on the reversed `template-messages-list` path with `project_uuid`, `start_date`, `end_date` (`%m-%d-%Y`) and `user`, with `celery.execute.send_task` patched, and MUST assert against literals the captured `data["start_date"]`, `data["end_date"]` and `data["title"]`:
  - for each zone in `UTC`, `Africa/Kigali`, `America/New_York`, `Europe/Dublin` and `America/Sao_Paulo`;
  - on single-day windows on 2026-03-08, 2026-11-01, 2026-03-29, 2026-10-25 and 2018-11-04 (Flows 025 FR-001);
  - on single-day windows on two reference dates, 2026-01-15 and 2026-07-15;
  - on one window crossing the spring transitions, 2026-03-01 to 2026-03-31;
  - on the single-day window 2018-02-17 (D-9).

  It MUST also cover the empty-timezone fallback to `UTC`, set with a queryset `update` because the field rejects it through the form. The timezone MUST reach the view only through `Org.timezone` stored by name and reloaded from the database. The test MUST NOT import `pytz` or `zoneinfo`, and MUST NOT compare timezone objects. Each case MUST run in a `subTest` labeled with the zone and dates. The same class MUST cover the refusal path (a user without `can_communicate_internally` gets 403 and no task is sent) and the unknown-user path (403 with the current body, no task sent).
- **FR-012 (contained diff)**: The pull request MUST NOT change files outside `.github/workflows/ci.yml`, `ci/`, `weni/utils/tests.py`, `weni/internal/msgs/tests/tests.py`, `specs/001-upgrade-protection-tests/` and `.specify/feature.json`. The plan's quickstart MUST provide the `git diff --name-only` guard command.
- **FR-013 (literals)**: Every expected value in FR-009 to FR-011 MUST be a literal captured by running the current code at the base commit, never computed in the test. A value that looks wrong MUST NOT be corrected: it records current behavior and is noted in the pull request description, together with the base commit and the versions of Django, `pytz`, `django-timezone-field` and the Flows commit used for the capture.
- **FR-014 (lint)**: The `lint` job MUST run the hooks of `.pre-commit-config.yaml`, with the versions and arguments declared there, over the files changed between the comparison base and the head (D-11). It MUST fail if any hook fails or modifies a file. It MUST NOT carry its own `black` or `flake8` version, arguments or ignore list.

## Test Strategy

| Success / acceptance criterion | How this repository proves it |
|--------------------------------|-------------------------------|
| AC-1 | The `lint` (FR-014) and `tests` jobs of `.github/workflows/ci.yml`, green on this spec's pull request. |
| AC-2 | The install guard step (FR-004), the runner's module-count check and `_FailedTest` handling (FR-005), and the logged Flows SHA and Django version. |
| AC-3 | `weni_ci.tests.WarningFilterTest` (FR-007), `weni_ci.tests.DeprecationBaselineTest` (FR-006), and the installed-set assertion of `weni.utils.tests.AppConfigParityTest` (FR-010). |
| AC-4 | `weni.utils.tests.UrlRoutesParityTest` (FR-009). |
| AC-5 | `weni.utils.tests.AppConfigParityTest` (FR-010). |
| AC-6 | `weni.internal.msgs.tests.tests.TemplateMessagesTimezoneParityTest` (FR-011). |
| AC-7 | `weni_ci.tests.BaselineComparisonTest`, a pure test of `compare_outcomes` covering: expected failure accepted; unexpected failure rejected; known entry passing rejected; unknown id rejected; skip rejected; `FLAKY` accepted either way and reported. Plus the `tests` job applying `KNOWN_FAILURES`. |
| AC-8 | The FR-012 diff guard, and review of `pyproject.toml`, `poetry.lock` and `CHANGELOG.md` showing no change. |

**Flow coverage**: the template-messages flow end to end: URL routing under `api/v2/internals/`, middleware, DRF authentication stub, the real `CanCommunicateInternally` check, `Project` lookup, `Org.timezone` read from the database, the conversion, the real Redis lock check, and the payload handed to Celery. Routing parity goes through the root URLconf as assembled by every `AppConfig.ready()`, so shadowing or reordering of patterns is caught. App config parity goes through the populated app registry.

**Failure paths covered**: refusal without `can_communicate_internally` (403, no task); unknown user (403, no task); the empty-timezone fallback; nonexistent local midnight (2018-11-04, `America/Sao_Paulo`); ambiguous local end of day (2018-02-17, `America/Sao_Paulo`); escalation of new deprecations (canaries); stale baseline entries in both baselines.

**Stubbed at the boundary**: Celery broker (`celery.execute.send_task`) and the OIDC provider (`APIClient.force_authenticate`). PostgreSQL and Redis are real CI services. No external network.

**Commands** (inside the Flows checkout, with the env of the Flow step 5):

```sh
poetry run python manage.py migrate
poetry run python manage.py test --keepdb --noinput --verbosity=2
poetry run python manage.py test --keepdb weni.utils.tests weni.internal.msgs.tests.tests weni_ci.tests
```

## Rollout and Rollback

1. Merge the pull request with both jobs green. No staging or production deployment: no runtime code changes and no release is published.
2. A repository admin marks `lint` and `tests` as required status checks on `main` (constitution `TODO(BRANCH_PROTECTION)`). Until then, the jobs report but do not block.
3. Follow-up specs of this repository replace `url()` and `default_app_config` and each removes its own `KNOWN_DEPRECATIONS` entries (the FR-006 ratchet forces it), without changing any literal of FR-009 or FR-010. The spec that adopts the Flows stage-1 branch changes `FLOWS_REF_DEFAULT` (or adds a second ref to the job) and updates the escalated categories (FR-003).

Rollback: revert the merge commit, and remove the required checks first if step 2 already happened. Nothing is deployed and nothing is persisted outside CI.

## Constitution Alignment

| Principle | How this spec complies | Exception + justification |
|-----------|------------------------|---------------------------|
| I. Version Control and Review | Introduces the green-CI gate the principle requires. One pull request, well under 2,000 changed lines (workflow, harness and three test modules). | Making the checks required is a platform action (Rollout step 2). |
| II. Security and Secrets | No secrets, `contents: read`, `pull_request` trigger, public Flows checkout, dependencies from Flows' `poetry.lock`, linters pinned in `.pre-commit-config.yaml`. | The unpinned `iso639` git install is inherited from Flows CI to reproduce its environment. Pinning it belongs to Flows. |
| IV. Explicit, Scoped Authorization | No permission changes. The flow test keeps `CanCommunicateInternally` active and covers the refusal path. | `IsAuthenticated` on the view stays (existing `TODO(IS_AUTHENTICATED)`). Removing it is a behavior change outside this scope. |
| V. Observability | The CI log content is defined (Observability). No runtime logging changes. | none |
| IX. Scalability and Peak Load | No runtime path. Peak load stated as unaffected, with the CI load bounded. | none |
| X. Backward-Compatible Data Evolution | No migration is added. `migrate` only applies existing `weni.*` migrations to the CI database. | none |
| XI. Versioned Contracts | No public interface changes (Contracts). | none |
| XII. Verification Integrity | Tests run against the pull request's code (FR-004) and the whole suite (FR-005). Nothing is skipped. Stubs only at the Celery and OIDC boundaries. Both baselines are explicit, carry a reason per entry, and fail when stale. No `# noqa`, `@skip` or new `.flake8` ignore. | Pre-existing failures and the 17 current deprecation emitters are tolerated only through the justified, ratcheting baselines of FR-006 and FR-008. That is the explicit justification the principle requires, and it is recorded here rather than in code. |
| XIII. Tests Exercise Flows | Timezone parity goes through the real endpoint, including refusal and failure paths. Route and app parity go through the real URLconf and app registry. | none |
| XIV. Code Clarity and Language | Code, identifiers and these documents are in English, although the Flows umbrella is in Portuguese. | none |
| XV. Proportional Design | The `weni.*` app list has one source of truth (Flows `settings.py.prod`, read with `ast`). Linter versions come from `.pre-commit-config.yaml`. The Flows ref is one env entry. | none |
| XVI. Explicit Over Clever | Timeouts, ref, baselines, zones and dates are named constants. The overlay does its work at settings import, discoverably, in one module. | none |
| XVII. Contained Changes | No production code, formatting or `flake8` fixes. The diff guard is in FR-012. | none |
| XVIII. Specification Traceability | Opens with `## Origin Without Product Spec`. The umbrella is cited by commit. Every AC maps to a test. | none |
| XX. Commit Messages | For example `chore: add pull request ci workflow`, `test: add weni upgrade parity tests`, `test: add timezone parity for template messages`. | none |
| XXI. Changelog Maintenance | No entry: nothing user-facing for package consumers, and no release. | none |

## Implementation Decisions

- **D-1 Install the pull request's code as a built package over the PyPI copy**: `pip install --no-deps --force-reinstall <checkout>` inside the Flows virtualenv after `poetry install`. The files land in the shared `site-packages/weni/` directory, which is how production gets the package. `--no-deps` keeps Flows' locked dependency set, so the environment matches production. Checking that this package's declared dependencies agree with Flows' lock belongs to the first spec that changes a dependency.
- **D-2 Enumerate test modules from the installed distribution**: listing them from `importlib.metadata.files("weni-rp-apps")` loads exactly the modules that will ship and only this distribution's (not `weni-commons`), whatever the `__init__.py` layout. Tests of apps not installed in production (`weni.grpc.channel`, `weni.grpc.classifier`) also run. If they fail because their app is not installed, the baseline records that reason.
- **D-3 Two filter shapes for "attributed to `weni.*`"**: a module regex `^weni\.` for warnings emitted from `weni` code (`url()` and every `stacklevel=2` deprecation), and a message regex `^'weni\.` for `RemovedInDjango41Warning`, because Django attributes `default_app_config` warnings to `django.apps.registry`. Each is limited to the two categories, so other packages' warnings are unaffected.
- **D-4 Deprecation baseline instead of an API change**: with escalation on, the 5 `url()` modules and the 12 `default_app_config` apps would raise during `django.setup()`, and the suite could not start. Replacing them is out of scope. So each emitter is listed in `KNOWN_DEPRECATIONS` with the `default` action (still printed), and FR-006's ratchet forces its removal in the spec that fixes it. Any new emitter fails immediately.
- **D-5 Known-failures baseline, captured and ratcheting**: capture runs the `tests` job three times on the pull request with `KNOWN_FAILURES` empty. The parity and harness tests must pass, and the rest of the suite is identical to the base commit, because no other file under `weni/` changes. A test that fails in all three runs is listed with its observed outcome (`FAIL` or `ERROR`) and a classified reason (environment, for example a missing service; app not installed; code defect; Flows drift) plus its follow-up. A test whose outcome differs across the runs is listed as `FLAKY`: either outcome is accepted, but it is printed in every summary, and its follow-up must fix the non-determinism (Principle XII requires deterministic suites). Entries are removed by the change that fixes them. The runner enforces that by failing on entries that pass.
- **D-6 Read the `weni.*` list from `settings.py.prod` with `ast`**: this keeps Flows' production list as the single source of truth and follows `FLOWS_REF` automatically, including the stage-1 branch. Rejected alternatives: copying the list into the overlay (it drifts from production); importing `settings.py.prod` (it requires production env vars such as `SECRET_KEY` and `OIDC_*`, and mutates dicts shared with `settings_common`, such as `RETENTION_PERIODS`, which would leak production values into the test settings). The `DISABLE_OIDC` branch is ignored: production runs with OIDC enabled.
- **D-7 Prerequisites and placeholders are explicit**: the overlay adds only what production adds for the `weni.*` apps (`django_grpc_framework`, `mozilla_django_oidc`, `GRPC_FRAMEWORK`, the OIDC backend settings). It also gives named, obviously fake values (for example `CI_PLACEHOLDER = "weni-ci-placeholder"`) only to the settings that loading the apps or running their tests requires and Flows dev settings lack. Candidates from the survey: `OIDC_RP_CLIENT_ID`, `OIDC_RP_CLIENT_SECRET`, `OIDC_OP_TOKEN_ENDPOINT`, `OIDC_OP_USER_ENDPOINT`, `CONNECT_BASE_URL`, `INFINITY_PLAN`, `ROUTER_PHONE_NUMBER_ID`, `SECRET_KEY_CHECK_LEGACY_USER`, `FIXED_SUPER_ACCESS_TOKEN`, `DISABLED_CHANNELS_INTEGRATIONS`, `COURIER_S3_ENDPOINT`, `HOTJAR_ID`, the `ANNOUNCEMENT_*` settings, `EMAIL_PORT`. The plan keeps only those actually needed.
- **D-8 Ref selection**: the default ref is versioned in the workflow file, so changing it is a reviewed one-line change. `workflow_dispatch` lets a developer run the suite against the stage-1 branch before the default moves. Job names exclude the ref, so required checks stay stable.
- **D-9 One case beyond the Flows 025 dates**: 2018-02-17 in `America/Sao_Paulo`. The end of that day (`23:59:59.999999`) was ambiguous when Brazil left daylight saving time. `pytz.localize` (`is_dst=False`) picks standard time, while `zoneinfo` with `fold=0` picks daylight time, so this is the case where the follow-up `pytz` → `zoneinfo` spec is most likely to change the result. The 025 dates are all kept. The two reference dates and the cross-transition window cover the "current date" requirement of Flows 025.
- **D-10 Template-messages tests include refusal and failure paths**: the flow has no test today, and Principle XIII requires refusal and failure coverage when a flow test is added. Only the cases in FR-011 are added. The lock-conflict path (409) and Celery send errors stay untested here, because they do not touch the conversion.
- **D-11 Lint only the changed files, through pre-commit** (decided 2026-12-15): the whole tree fails today (24 files that `black` would reformat, 26 `flake8` violations), and fixing that here would break Principle XVII. Running the configured hooks on the changed files enforces exactly what contributors already run locally (Development Workflow: pre-commit hooks MUST be installed), and keeps `.pre-commit-config.yaml` as the single source of linter versions and arguments (Principle XV). Every file a change touches must come out clean. A change that touches a file with existing violations fixes them in its own commit. The new files of this spec are linted by the job on its own pull request. Rejected: the whole tree after a formatting-only pull request (one more pull request before CI exists, with no gain for the upgrade); the whole tree against a list of files that already fail (a third baseline to maintain, for a problem pre-commit already solves).
