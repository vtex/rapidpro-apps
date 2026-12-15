---
description: "Task list for Django upgrade protection tests and PR CI"
---

# Tasks: Django upgrade protection tests and PR CI for weni-rp-apps

**Input**: Design documents from `/specs/001-upgrade-protection-tests/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/, quickstart.md

**Tests**: Included. The feature is the test harness, the parity tests, and the workflow. The spec names each test class.

**Organization**: The engineering spec has acceptance criteria and no user-story section. The stories below are those criteria, grouped so each group can be checked on its own. Priorities follow the spec's scope order: the baseline contract and the overlay first, then the workflow, then the parity tests.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependency on an unfinished task)
- **[Story]**: US1–US5 on story tasks only. Setup, Foundational, and Polish have no story label

## Path Conventions

```text
.github/workflows/ci.yml
ci/weni_ci/__init__.py
ci/weni_ci/settings.py
ci/weni_ci/runner.py
ci/weni_ci/baseline.py
ci/weni_ci/known_failures.py
ci/weni_ci/deprecations.py
ci/weni_ci/tests.py
weni/utils/tests.py
weni/internal/msgs/tests/tests.py
```

`ci/` is not part of the Poetry package. Do not edit `pyproject.toml`, `poetry.lock`, or `CHANGELOG.md`.

## Phase 1: Setup

**Purpose**: Make `weni_ci` importable from `PYTHONPATH=ci`

- [X] T001 Create `ci/weni_ci/__init__.py` as an empty package marker so `PYTHONPATH=<checkout>/ci` imports `weni_ci`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: The overlay, the runner, and both baseline modules. No story runs inside Flows until this phase is complete

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T002 [P] Create `ci/weni_ci/known_failures.py` with `KNOWN_FAILURES = {}`. Document the entry fields in the module docstring, quoting the data model: key is the unittest id; `outcome` is `FAIL`, `ERROR`, or `FLAKY` (no `SKIP`, no `PASS`); `reason` is `environment`, `app-not-installed`, `code-defect`, or `flows-drift`, plus a sentence; `follow_up` is a spec path in this repository or an issue URL
- [X] T003 [P] Create `ci/weni_ci/deprecations.py` with `KNOWN_DEPRECATIONS`, one entry per emitter, each with `category`, exactly one of `module` or `message`, and `reason`. Five `RemovedInDjango40Warning` entries use an anchored module regex: `^weni\.analytics_api\.urls$`, `^weni\.ticketer_queues\.urls$`, `^weni\.s3\.urls$`, `^weni\.channel_stats\.urls$`, `^weni\.auth\.urls$`. Twelve `RemovedInDjango41Warning` entries use an anchored message regex of the form `^'weni\.s3' defines default_app_config`, for `weni.orgs_api`, `weni.channel_stats`, `weni.auth`, `weni.template_message`, `weni.analytics_api`, `weni.ticketer_queues`, `weni.s3`, `weni.grpc.core`, `weni.grpc.org`, `weni.grpc.user`, `weni.grpc.flow`, and `weni.grpc.statistic`. `reason` names the emitter and says a later spec removes the entry by replacing the API
- [X] T004 [P] Implement `compare_outcomes(loaded_ids, results, known_failures)` in `ci/weni_ci/baseline.py` with no Django import. `results` maps an id to `PASS`, `FAIL`, `ERROR`, `SKIP`, or `UNEXPECTED_SUCCESS`. Return `expected`, `unexpected`, and `stale` using the contract table: a `FAIL` or `ERROR` entry with that result is `expected`; a `FLAKY` entry with `PASS`, `FAIL`, or `ERROR` is `expected`; a `FAIL` or `ERROR` result with no entry is `unexpected`; `SKIP` or `UNEXPECTED_SUCCESS` is `unexpected` with or without an entry; a `FAIL` or `ERROR` entry whose result is `PASS` is `stale`; an entry whose id is not in `loaded_ids` is `stale`
- [X] T005 [P] Implement `ci/weni_ci/settings.py` per research.md "Placeholder settings" and "Reading the production app list": `from temba.settings_ci import *`; parse `temba/settings.py.prod` with `ast` and collect `weni.*` string constants from every `INSTALLED_APPS += (...)` tuple in order; ignore `If` nodes; raise `ImproperlyConfigured` when the file does not parse or the list is empty; drop `weni.*` entries already present and append the parsed list, inserting `django_grpc_framework` and `mozilla_django_oidc` immediately before it when absent. Define `CI_PLACEHOLDER = "weni-ci-placeholder"` and `CI_UNUSED_ORIGIN = "https://weni-ci.invalid"`, then set `INFINITY_PLAN = "infinity"`, `ROUTER_PHONE_NUMBER_ID = "0"`, `DISABLED_CHANNELS_INTEGRATIONS = ()`, `CONNECT_BASE_URL = CI_UNUSED_ORIGIN`, `COURIER_S3_ENDPOINT = CI_UNUSED_ORIGIN`, `FIXED_SUPER_ACCESS_TOKEN = CI_PLACEHOLDER`, `SECRET_KEY_CHECK_LEGACY_USER = CI_PLACEHOLDER`, `OIDC_RP_CLIENT_ID = CI_PLACEHOLDER`, `OIDC_RP_CLIENT_SECRET = CI_PLACEHOLDER`, `OIDC_OP_TOKEN_ENDPOINT = CI_UNUSED_ORIGIN + "/token"`, `OIDC_OP_USER_ENDPOINT = CI_UNUSED_ORIGIN + "/user"`, `GRPC_FRAMEWORK = {"ROOT_HANDLERS_HOOK": "weni.grpc.core.urls.grpc_handlers"}` (leave `SERVER_INTERCEPTORS` unset), append `"weni.auth.backends.WeniOIDCAuthenticationBackend"` to `AUTHENTICATION_BACKENDS`, and set `OIDC_DRF_AUTH_BACKEND` to that path. Install warning filters in order: `error` for `RemovedInDjango40Warning` and `RemovedInDjango41Warning` with `module=r"^weni\."`; `error` for `RemovedInDjango41Warning` with `message=r"^'weni\."`; then `default` for each `KNOWN_DEPRECATIONS` entry. Skip a category `django.utils.deprecation` does not define. Set `TEST_RUNNER = "weni_ci.runner.WeniTestRunner"`. Do not add `weni.grpc.channel` or `weni.grpc.classifier`. Depends on T003
- [X] T006 [P] Implement `ci/weni_ci/runner.py` with `WeniTestRunner` subclassing `temba.tests.runner.TembaTestRunner`. When no label is given, build labels from `importlib.metadata.files("weni-rp-apps")` matching `weni/**/tests.py`, `weni/**/test_*.py`, and `weni/**/tests/*.py`, excluding `__init__.py`, plus `weni_ci.tests`; raise `ImproperlyConfigured` when that list is empty. A module that fails to import stays a `unittest.loader._FailedTest` and is subject to the baseline. Override `suite_result` to return the size of `unexpected` plus `stale` from `compare_outcomes`, and print the three lists. Do not pass `warnings` to the unittest runner. Depends on T002 and T004

**Checkpoint**: `weni_ci.settings` imports inside a Flows checkout, and `compare_outcomes` is importable with no Django installed

---

## Phase 3: User Story 1 - Known failures are recorded, not skipped (Priority: P1) MVP

**Goal**: The comparison accepts a declared failure and rejects a new failure, a skip, a stale entry, and an unexpected success (spec AC-7, FR-008)

**Independent Test**: From the repository root, `PYTHONPATH=ci python -m unittest weni_ci.tests.BaselineComparisonTest`. No Django, no Flows, no database

### Tests for User Story 1

- [X] T007 [US1] Add `BaselineComparisonTest` to `ci/weni_ci/tests.py` covering every row of the table in `specs/001-upgrade-protection-tests/contracts/baselines.md`: expected failure accepted; unexpected failure rejected; known entry passing rejected; unknown id rejected; skip rejected; `FLAKY` accepted on both a pass and a failure and reported either way. Assert that no key of `KNOWN_FAILURES` starts with `weni.utils.tests`, `weni.internal.msgs.tests.tests`, or `weni_ci.tests`

**Checkpoint**: `BaselineComparisonTest` passes with the empty `KNOWN_FAILURES`

---

## Phase 4: User Story 2 - The overlay escalates weni deprecations (Priority: P1)

**Goal**: The production `weni.*` apps load, warnings of the two categories from `weni` raise unless they are in `KNOWN_DEPRECATIONS`, and an entry whose emitter is gone fails the suite (spec AC-3, FR-003, FR-006, FR-007)

**Independent Test**: In a Flows checkout at `main`, with this tree installed and `DJANGO_SETTINGS_MODULE=weni_ci.settings` (commands in `specs/001-upgrade-protection-tests/quickstart.md`), `poetry run python manage.py test --keepdb weni_ci.tests.WarningFilterTest weni_ci.tests.DeprecationBaselineTest`

### Tests for User Story 2

- [X] T008 [US2] Add `WarningFilterTest` and `DeprecationBaselineTest` to `ci/weni_ci/tests.py`. `WarningFilterTest` asserts, while tests are running, that `warnings.warn_explicit` of `RemovedInDjango40Warning` and `RemovedInDjango41Warning` with `module="weni.not_in_baseline"` raises, that a `RemovedInDjango41Warning` whose message starts with `'weni.not_an_app'` raises, and that the same categories with module `temba.example` or `django.example` do not raise. `DeprecationBaselineTest` asserts each `KNOWN_DEPRECATIONS` entry still emits: `runpy.run_module` under the entry's own module name for a `module` entry, and `AppConfig.create(name)` for a `message` entry, inside `warnings.catch_warnings(record=True)`. Depends on T005 and T007 (same file as T007)

**Checkpoint**: Both classes pass inside Flows. A warning from `weni` that is not listed raises

---

## Phase 5: User Story 3 - Pull request CI runs lint and this checkout (Priority: P1)

**Goal**: Every pull request and every push to `main` runs `lint` and `tests`, and `tests` runs this checkout's `weni` modules inside Flows rather than the PyPI copy (spec AC-1, AC-2, FR-001, FR-002, FR-004, FR-014)

**Independent Test**: A run of `.github/workflows/ci.yml` on the branch. The `tests` log prints the Flows SHA, `django.get_version()`, the `direct_url.json` body, and a module count greater than zero. The job stays red until Phase 8 fills `KNOWN_FAILURES`; that red is the empty baseline, not a broken guard

### Implementation for User Story 3

- [X] T009 [US3] Create `.github/workflows/ci.yml` with `permissions: contents: read`, concurrency group `ci-${{ github.workflow }}-${{ github.ref }}` and `cancel-in-progress: true`, triggers `pull_request`, `push` to `main`, and `workflow_dispatch` input `flows_ref`. Set workflow env `FLOWS_REF_DEFAULT=main`, `LINT_TIMEOUT_MINUTES=15`, `TESTS_TIMEOUT_MINUTES=60`. Add job `lint` (`ubuntu-latest`, Python 3.11, `timeout-minutes` from `fromJSON(env.LINT_TIMEOUT_MINUTES)`, checkout `fetch-depth: 0`) that runs `pip install pre-commit==2.20.0` and `pre-commit run --from-ref <base> --to-ref <head>` using `pull_request.base.sha` and `pull_request.head.sha`, or `github.event.before` and `github.sha` on a push. Fail when the base is the all-zero SHA or is not in the history. Do not set a `black` or `flake8` version, argument, or ignore in the workflow
- [X] T010 [US3] Add job `tests` to `.github/workflows/ci.yml` (`timeout-minutes` from `fromJSON(env.TESTS_TIMEOUT_MINUTES)`). Check out `weni-ai/flows` at `inputs.flows_ref` or `env.FLOWS_REF_DEFAULT` and print the resolved SHA. Reproduce spec FR-002 (Python 3.11, Poetry 2.2.0, PostgreSQL 15, PostGIS 3.5, Redis 7, apt packages `libgdal-dev gettext libmagic1`, `poetry add git+https://github.com/noumar/iso639.git` before `poetry install`, symlink `temba/settings.py.dev` to `temba/settings.py`). Do not start Elasticsearch, Node, or Mailroom. Cache the virtualenv on `flows/poetry.lock`, then `poetry run pip install --no-deps --force-reinstall` of this checkout. Fail unless `weni_rp_apps-*.dist-info/direct_url.json` has a `file://` `url` of the checkout and `dir_info.editable` is not true; print the file body and `django.get_version()`. Run `manage.py migrate` and `manage.py test --keepdb --noinput --verbosity=2` with no labels, `PYTHONPATH` pointing at `ci/`, and `DJANGO_SETTINGS_MODULE=weni_ci.settings`. Do not set `PYTHONWARNINGS` or `-W`. Do not retry. Depends on T009

**Checkpoint**: The install guard passes and the log shows this checkout. Known failures may still fail the job

---

## Phase 6: User Story 4 - Route and app-config parity (Priority: P2)

**Goal**: Resolving and reversing the five `url()` modules, and the class and label of every installed `weni.*` app, match literals captured from the current code (spec AC-4, AC-5, FR-009, FR-010, FR-013)

**Independent Test**: In the Flows checkout from the quickstart, `poetry run python manage.py test --keepdb weni.utils.tests`. Each `subTest` compares strings and dicts only

### Implementation for User Story 4

- [X] T011 [US4] Run one uncommitted capture script inside the Flows checkout with the overlay and this tree installed. Print, and keep outside the repository, the `resolve` triple (dotted view path from `func.view_class`, else `func.cls`, else the function; `url_name`; `kwargs`) and the `reverse` path for every route in `weni/analytics_api/urls.py`, `weni/ticketer_queues/urls.py`, `weni/s3/urls.py`, `weni/channel_stats/urls.py`, and `weni/auth/urls.py` (the `oidc/` include through each name in `mozilla_django_oidc.urls`, and the four `path()` routes), including bare, `.json`, and `.api` forms and one `ticketer_queues` path that matches only because the regex has no leading anchor. Print each installed `weni.*` app's dotted `AppConfig` path and `label`. Print the timezone payloads for T013 in the same run. Delete the script. Do not add it to the diff. Record the base commit and the Django, `pytz`, `django-timezone-field`, and Flows SHA
- [X] T012 [P] [US4] Create `weni/utils/tests.py` with `UrlRoutesParityTest` and `AppConfigParityTest`. Paste the T011 literals. Cover the routes, suffixes, and unanchored `ticketer_queues` path from T011, and assert the installed `weni.*` set plus each app's class path and label. Compare only strings and dicts. Do not import `pytz` or `zoneinfo`. Do not compute an expected value in the test. Depends on T011

**Checkpoint**: `weni.utils.tests` passes against the current code. Changing a route pattern fails the affected case

---

## Phase 7: User Story 5 - Template-message timezone parity (Priority: P2)

**Goal**: The UTC window `convert_dates_with_timezone` hands to the Celery task matches captured literals, with the timezone read from `Org.timezone` and with no `pytz` or `zoneinfo` import in the test (spec AC-6, FR-011, FR-013)

**Independent Test**: `poetry run python manage.py test --keepdb weni.internal.msgs.tests.tests.TemplateMessagesTimezoneParityTest` in the Flows checkout. Refusal and unknown-user cases return 403 and send no task

### Implementation for User Story 5

- [X] T013 [P] [US5] Fill `weni/internal/msgs/tests/tests.py` (it is empty today) with `TemplateMessagesTimezoneParityTest`. Call `GET` on the reversed `template-messages-list` path with `project_uuid`, `start_date`, `end_date` (`%m-%d-%Y`), and `user`, patching `celery.execute.send_task`. Write `Org.timezone` by name and reload it. Assert `data["start_date"]`, `data["end_date"]`, and `data["title"]` against the T011 literals for `UTC`, `Africa/Kigali`, `America/New_York`, `Europe/Dublin`, and `America/Sao_Paulo`, on one-day windows `2026-03-08`, `2026-11-01`, `2026-03-29`, `2026-10-25`, `2018-11-04`, `2026-01-15`, `2026-07-15`, and `2018-02-17`, plus the window `2026-03-01` through `2026-03-31`, plus the empty-timezone fallback set with a queryset `update`. Each case is a `subTest` labeled with the zone and the dates. Assert that a user without `can_communicate_internally` gets 403 and no task is sent, and that an unknown user gets 403 with the current body and no task is sent. Do not import `pytz` or `zoneinfo`. Do not compare timezone objects. Do not replace `permission_classes`. Depends on T011

**Checkpoint**: The parity class passes, including the 403 cases. A change to `localize` fails the affected `subTest`

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose**: Make the `tests` job green without skipping failures, and prove the diff stayed inside the spec

- [X] T014 Fill `KNOWN_FAILURES` in `ci/weni_ci/known_failures.py` from three `tests` runs of `.github/workflows/ci.yml` with the dict still empty. A test that fails all three times is listed with the observed outcome `FAIL` or `ERROR`. An id whose outcome differs across the runs is `FLAKY`. `reason` is `environment`, `app-not-installed`, `code-defect`, or `flows-drift`, plus a sentence (classify a `weni.grpc.channel` or `weni.grpc.classifier` failure caused by the app not being installed as `app-not-installed`). `follow_up` is a spec path in this repository or an issue URL. Do not add an id under `weni.utils.tests`, `weni.internal.msgs.tests.tests`, or `weni_ci.tests`; if one of those fails, fix it. After the fill, `unexpected` and `stale` are empty. Depends on T010, T012, and T013
- [ ] T015 Run the diff guard in `specs/001-upgrade-protection-tests/quickstart.md` (`git diff --name-only origin/main...HEAD`) and confirm every path is under `.github/workflows/ci.yml`, `ci/`, `weni/utils/tests.py`, `weni/internal/msgs/tests/tests.py`, `specs/001-upgrade-protection-tests/`, or `.specify/feature.json`. Put the T011 base commit and the Django, `pytz`, `django-timezone-field`, and Flows SHA in the pull request description. Depends on T014

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: no dependencies
- **Foundational (Phase 2)**: depends on Setup. Blocks every story
- **US1 (Phase 3)**: depends on Foundational. No other story
- **US2 (Phase 4)**: depends on Foundational and on T007, because both tests share `ci/weni_ci/tests.py`
- **US3 (Phase 5)**: depends on Foundational. Does not depend on US1 or US2 to be written; the job runs those tests once they exist
- **US4 (Phase 6)**: depends on Foundational. T012 depends on T011
- **US5 (Phase 7)**: depends on T011 (the capture). The test file does not depend on `weni/utils/tests.py`
- **Polish (Phase 8)**: depends on US3, US4, and US5, so the three runs observe the final suite

### User Story Dependencies

- **US1 (P1)**: after Foundational. No Flows
- **US2 (P1)**: after US1 only because of the shared test file. Needs a Flows checkout
- **US3 (P1)**: after Foundational. Independently checkable by reading the workflow log
- **US4 (P2)**: after Foundational. The capture (T011) also feeds US5
- **US5 (P2)**: after T011. Can be written in parallel with T012

### Parallel Opportunities

- T002, T003, and T004 together
- T005 and T006 together, after T002–T004
- T012 and T013 together, after T011
- US3 (the workflow file) can be written while US1's test is being written; they touch different files

### Parallel Example: Foundational

```bash
# Together, three modules with no shared import:
# T002 ci/weni_ci/known_failures.py
# T003 ci/weni_ci/deprecations.py
# T004 ci/weni_ci/baseline.py

# Then together:
# T005 ci/weni_ci/settings.py
# T006 ci/weni_ci/runner.py
```

### Parallel Example: Parity tests

```bash
# After T011 has printed the literals:
# T012 weni/utils/tests.py
# T013 weni/internal/msgs/tests/tests.py
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Finish Phase 1 and Phase 2
2. Finish T007
3. Stop and run `PYTHONPATH=ci python -m unittest weni_ci.tests.BaselineComparisonTest`

US1 proves the baseline contract and nothing else. AC-1 is not met until Phase 8.

### Incremental Delivery

1. Setup + Foundational, then US1 (no Flows required)
2. US2 inside a local Flows checkout (overlay and warnings)
3. US3 pushed to the branch (the guard and the log; the job may be red)
4. US4 and US5 (parity). Push; the same workflow picks the new modules up
5. Phase 8. The pull request is ready when `lint` and `tests` are both green and the diff guard is clean

### Parallel Team Strategy

After Foundational: one person writes `ci/weni_ci/tests.py` (US1 then US2), another writes `.github/workflows/ci.yml` (US3). After T011, one person writes `weni/utils/tests.py` and another writes `weni/internal/msgs/tests/tests.py`.

---

## Notes

- Do not commit the capture script (T011)
- Do not skip a failing test, add `# noqa`, or extend `.flake8`
- Suggested commits follow Conventional Commits, for example `test: compare known failures without django` and `ci: run weni suite inside flows`
- The pull request stays in draft until T015, because AC-1 requires both jobs green

---

## Phase 9: Convergence

T014 and T015 already name this work and are still open. These tasks restate the gaps so they stay traceable after the checked tasks. Do not invent entries, and do not skip a failing test.

- [X] T016 Fill `KNOWN_FAILURES` in `ci/weni_ci/known_failures.py` from three `tests` runs of `.github/workflows/ci.yml` against Flows `main` per FR-008 (missing). The dict is still `{}`. A test that fails all three times is `FAIL` or `ERROR`; an id whose outcome differs is `FLAKY`. `reason` is `environment`, `app-not-installed`, `code-defect`, or `flows-drift`, plus a sentence. `follow_up` is a spec path in this repository or an issue URL. Do not add an id under `weni.utils.tests`, `weni.internal.msgs.tests.tests`, or `weni_ci.tests`. After the fill, `unexpected` and `stale` are empty.
- [ ] T017 Run `git diff --name-only origin/main...HEAD` and confirm every path is under `.github/workflows/ci.yml`, `ci/`, `weni/utils/tests.py`, `weni/internal/msgs/tests/tests.py`, `specs/001-upgrade-protection-tests/`, or `.specify/feature.json`, then put the capture versions in the pull request description per FR-012 and FR-013 (missing). Record base commit `81be0a1610f38ae770dc9b81ac00a5f36e1e84b3`, Django 3.2.25, pytz 2025.2, django-timezone-field 5.1, and the Flows SHA the job checked out.
