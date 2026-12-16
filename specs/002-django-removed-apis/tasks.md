---
description: "Task list for replacing Django 4.0 and 4.1 APIs removed from weni-rp-apps"
---

# Tasks: Replace Django 4.0 and 4.1 APIs removed from weni-rp-apps

**Input**: Design documents from `/specs/002-django-removed-apis/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/, quickstart.md

**Tests**: No new test modules. The spec requires `weni/utils/tests.py` and `ci/weni_ci/tests.py` to pass unchanged. Tasks run those tests; they do not edit them.

**Organization**: The engineering spec has acceptance criteria and no user-story section. US1 is AC-1 plus the five `url()` baseline rows (AC-3 for those emitters). US2 is AC-2 plus the twelve `default_app_config` rows, and the changelog bullet (AC-5) rides that commit. AC-4 is the polish check.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependency on an unfinished task)
- **[Story]**: US1 or US2 on story tasks only. Setup, Foundational, and Polish have no story label

## Path Conventions

```text
weni/auth/urls.py
weni/s3/urls.py
weni/ticketer_queues/urls.py
weni/channel_stats/urls.py
weni/analytics_api/urls.py
weni/auth/__init__.py
weni/s3/__init__.py
weni/ticketer_queues/__init__.py
weni/channel_stats/__init__.py
weni/analytics_api/__init__.py
weni/orgs_api/__init__.py
weni/template_message/__init__.py
weni/grpc/core/__init__.py
weni/grpc/org/__init__.py
weni/grpc/user/__init__.py
weni/grpc/flow/__init__.py
weni/grpc/statistic/__init__.py
weni/grpc/channel/__init__.py
weni/grpc/classifier/__init__.py
ci/weni_ci/deprecations.py
CHANGELOG.md
```

Do not edit `pyproject.toml`, `poetry.lock`, `weni/utils/tests.py`, `ci/weni_ci/settings.py`, `ci/weni_ci/tests.py`, `ci/weni_ci/known_failures.py`, or any `apps.py`. Do not edit gRPC services, serializers, handlers, protos, or `weni/grpc/**/urls.py`. Do not edit `pytz` call sites.

## Phase 1: Setup

**Purpose**: Confirm spec 001 is already in the branch. This change adds no dependency and no package.

- [X] T001 Confirm `ci/weni_ci/deprecations.py` still defines `_URL_MODULES` (five modules) and `_DEFAULT_APP_CONFIGS` (twelve apps), `weni/utils/tests.py` defines `UrlRoutesParityTest` and `AppConfigParityTest`, and `.github/workflows/ci.yml` exists. Do not edit those files in this task. If any is missing, stop: `specs/001-upgrade-protection-tests` is not in this branch. Do not add `django-upgrade` to `pyproject.toml` or `poetry.lock`. Leave the version at `2.13.2`.

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: The warning filters and the parity tests already exist. This phase only locks the files that must stay untouched so later tasks cannot "fix" them.

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T002 Leave `ci/weni_ci/settings.py` unmodified for the whole change. Its filter order stays: `error` for `RemovedInDjango40Warning` and `RemovedInDjango41Warning` with `module=r"^weni\."`; `error` for `RemovedInDjango41Warning` with `message=r"^'weni\."`; then `default` for each `KNOWN_DEPRECATIONS` entry. Also leave `ci/weni_ci/tests.py`, `ci/weni_ci/known_failures.py`, and `weni/utils/tests.py` unmodified. An empty `KNOWN_DEPRECATIONS` adds no `default` exemption; do not add one in settings.

**Checkpoint**: Spec 001 is present and the files above are out of scope. Story work can begin.

---

## Phase 3: User Story 1 - Routes stay on `re_path` (Priority: P1) MVP

**Goal**: The five `url()` calls become `re_path` with the same regex, `include` in auth comes from `django.urls`, and the five `RemovedInDjango40Warning` baseline rows leave in the same commit (spec AC-1, and AC-3 for those emitters). Contract: `specs/002-django-removed-apis/contracts/url-patterns.md`.

**Independent Test**: Inside the Flows checkout from `specs/002-django-removed-apis/quickstart.md`, `poetry run python manage.py test --keepdb --noinput weni.utils.tests.UrlRoutesParityTest weni_ci.tests.DeprecationBaselineTest weni_ci.tests.WarningFilterTest`. `weni/utils/tests.py` has no diff. The twelve `default_app_config` rows are still in `KNOWN_DEPRECATIONS`.

### Implementation for User Story 1

- [X] T003 [P] [US1] In `weni/auth/urls.py`, replace `from django.conf.urls import include, url` and `from django.urls import path` with the single line `from django.urls import include, path, re_path`. Change `url(r"^oidc/", include("mozilla_django_oidc.urls"))` to `re_path(r"^oidc/", include("mozilla_django_oidc.urls"))`. Keep regex `r"^oidc/"`. Do not change the four `path()` routes (`check-user-legacy`, `weni-authenticate`, `weni-flow-editor`, `weni-org-home`) or their converters.
- [X] T004 [P] [US1] In `weni/s3/urls.py`, replace `from django.conf.urls import url` with `from django.urls import re_path` and the `url(` call with `re_path(`. Keep regex `r"^file/(?P<path>[\w\-./]+)$"`, view `WeniFileCallbackView`, and name `file_callback`. Do not wrap it in `format_suffix_patterns`. Do not convert the group to a converter.
- [X] T005 [P] [US1] In `weni/ticketer_queues/urls.py`, replace `from django.conf.urls import url` with `from django.urls import re_path` and the `url(` call with `re_path(`. Keep regex `r"ticketer_queues$"` (no leading `^`), name `api.v2.ticketer_queues`, and `format_suffix_patterns(urlpatterns, allowed=["json", "api"])`. Do not rewrite the pattern as `path("ticketer_queues")`.
- [X] T006 [P] [US1] In `weni/channel_stats/urls.py`, replace `from django.conf.urls import url` with `from django.urls import re_path` and the `url(` call with `re_path(`. Keep regex `r"^channel_stats$"`, name `api.v2.channel_stats.channels`, and `format_suffix_patterns(urlpatterns, allowed=["json", "api"])`. Do not rewrite the pattern as `path("channel_stats")`.
- [X] T007 [P] [US1] In `weni/analytics_api/urls.py`, replace `from django.conf.urls import url` with `from django.urls import re_path` and the `url(` call with `re_path(`. Keep regex `r"^analytics/contacts/$"`, name `api.v2.analytics.contacts`, and `format_suffix_patterns(urlpatterns, allowed=["json", "api"])`. Do not rewrite the pattern as `path("analytics/contacts/")`.
- [X] T008 [US1] In `ci/weni_ci/deprecations.py`, delete `_URL_MODULES` and the five `RemovedInDjango40Warning` entries built from it (`weni.analytics_api.urls`, `weni.ticketer_queues.urls`, `weni.s3.urls`, `weni.channel_stats.urls`, `weni.auth.urls`). Keep `_DEFAULT_APP_CONFIGS` and its twelve entries if they are still present. If US2 already removed those twelve, set `KNOWN_DEPRECATIONS = ()`. Do not edit `ci/weni_ci/settings.py`. Commit T003–T008 together with message `refactor: replace url with re_path`. Do not commit the URL edits without this baseline edit: `DeprecationBaselineTest` fails if a row remains, and `django.setup()` raises if the row is removed while `url()` remains (research.md R3).

**Checkpoint**: US1 is green on its own. `UrlRoutesParityTest` passes with unmodified literals. Five `url()` warnings are now errors. The twelve app-config warnings are still exempted.

---

## Phase 4: User Story 2 - `default_app_config` is removed (Priority: P2)

**Goal**: The fourteen package markers no longer assign `default_app_config`, the twelve installed-app baseline rows leave in the same commit, and `CHANGELOG.md` gains the Changed bullet (spec AC-2, AC-3 for those emitters, AC-5). Contract: `specs/002-django-removed-apis/contracts/app-config.md`. Each file stays a regular package and is 0 bytes (research.md R2). A file whose only byte is a newline fails `lint`: `end-of-file-fixer` v4.4.0 truncates it and the hook then reports a modification.

**Independent Test**: `poetry run python manage.py test --keepdb --noinput weni.utils.tests.AppConfigParityTest weni_ci.tests.DeprecationBaselineTest weni_ci.tests.WarningFilterTest`. `rg -n "default_app_config" weni` prints nothing. Installed class paths and labels stay the literals in `weni/utils/tests.py` `_APPS`, including `weni.auth` / `weni_auth`.

### Implementation for User Story 2

- [X] T009 [P] [US2] Make `weni/orgs_api/__init__.py` a 0-byte file. Delete `default_app_config = "weni.orgs_api.apps.OrgApiConfig"`. Do not delete the file. Do not edit `weni/orgs_api/apps.py`.
- [X] T010 [P] [US2] Make `weni/channel_stats/__init__.py` a 0-byte file. Delete `default_app_config = "weni.channel_stats.apps.ChannelStatsConfig"`. Do not delete the file. Do not edit `weni/channel_stats/apps.py`.
- [X] T011 [P] [US2] Make `weni/auth/__init__.py` a 0-byte file. Delete `default_app_config = "weni.auth.apps.AuthConfig"`. Do not delete the file. Do not edit `weni/auth/apps.py`. The class keeps `label = "weni_auth"`.
- [X] T012 [P] [US2] Make `weni/template_message/__init__.py` a 0-byte file. Delete `default_app_config = "weni.template_message.apps.TemplateMessageConfig"`. Do not delete the file. Do not edit `weni/template_message/apps.py`.
- [X] T013 [P] [US2] Make `weni/analytics_api/__init__.py` a 0-byte file. Delete `default_app_config = "weni.analytics_api.apps.AnalyticsApiConfig"`. Do not delete the file. Do not edit `weni/analytics_api/apps.py`.
- [X] T014 [P] [US2] Make `weni/ticketer_queues/__init__.py` a 0-byte file. Delete `default_app_config = "weni.ticketer_queues.apps.TicketerQueuesConfig"`. Do not delete the file. Do not edit `weni/ticketer_queues/apps.py`.
- [X] T015 [P] [US2] Make `weni/s3/__init__.py` a 0-byte file. Delete `default_app_config = "weni.s3.apps.S3Config"`. Do not delete the file. Do not edit `weni/s3/apps.py`.
- [X] T016 [P] [US2] Make `weni/grpc/core/__init__.py` a 0-byte file. Delete `default_app_config = "weni.grpc.core.apps.GrpcCentralConfig"`. Do not delete the file. Do not edit `weni/grpc/core/apps.py` or any other file under `weni/grpc/core/`.
- [X] T017 [P] [US2] Make `weni/grpc/org/__init__.py` a 0-byte file. Delete `default_app_config = "weni.grpc.org.apps.OrgGrpcConfig"`. Do not delete the file. Do not edit `weni/grpc/org/apps.py` or any other file under `weni/grpc/org/`.
- [X] T018 [P] [US2] Make `weni/grpc/user/__init__.py` a 0-byte file. Delete `default_app_config = "weni.grpc.user.apps.UserGrpcConfig"`. Do not delete the file. Do not edit `weni/grpc/user/apps.py` or any other file under `weni/grpc/user/`.
- [X] T019 [P] [US2] Make `weni/grpc/flow/__init__.py` a 0-byte file. Delete `default_app_config = "weni.grpc.flow.apps.FlowGrpcConfig"`. Do not delete the file. Do not edit `weni/grpc/flow/apps.py` or any other file under `weni/grpc/flow/`.
- [X] T020 [P] [US2] Make `weni/grpc/statistic/__init__.py` a 0-byte file. Delete `default_app_config = "weni.grpc.statistic.apps.StatisticGrpcConfig"`. Do not delete the file. Do not edit `weni/grpc/statistic/apps.py` or any other file under `weni/grpc/statistic/`.
- [X] T021 [P] [US2] Make `weni/grpc/channel/__init__.py` a 0-byte file. Delete `default_app_config = "weni.grpc.channel.apps.ChannelGrpcConfig"`. Do not delete the file. This app is not installed and has no `KNOWN_DEPRECATIONS` row. Do not edit `weni/grpc/channel/apps.py` or any other file under `weni/grpc/channel/`.
- [X] T022 [P] [US2] Make `weni/grpc/classifier/__init__.py` a 0-byte file. Delete `default_app_config = "weni.grpc.classifier.apps.ClassifierGrpcConfig"`. Do not delete the file. This app is not installed and has no `KNOWN_DEPRECATIONS` row. Do not edit `weni/grpc/classifier/apps.py` or any other file under `weni/grpc/classifier/`.
- [X] T023 [US2] In `ci/weni_ci/deprecations.py`, delete `_DEFAULT_APP_CONFIGS` and the twelve `RemovedInDjango41Warning` entries built from it (`weni.orgs_api`, `weni.channel_stats`, `weni.auth`, `weni.template_message`, `weni.analytics_api`, `weni.ticketer_queues`, `weni.s3`, `weni.grpc.core`, `weni.grpc.org`, `weni.grpc.user`, `weni.grpc.flow`, `weni.grpc.statistic`). Do not add rows for `weni.grpc.channel` or `weni.grpc.classifier`. If the five `url()` rows are already gone, the module ends as a docstring plus `KNOWN_DEPRECATIONS = ()`. The docstring states that those emitters were removed by this spec and that a new emitter is not added here. If US1 has not landed, keep the five `url()` rows. Do not edit `ci/weni_ci/settings.py`.
- [X] T024 [US2] Under `## [Unreleased]` in `CHANGELOG.md`, add `### Changed` and one bullet: `Replace django.conf.urls.url with django.urls.re_path and remove default_app_config. Route matching and app configuration are unchanged on Django 3.2.` Do not add a version heading, do not bump `pyproject.toml`, and do not reformat older flat bullets. Commit T009–T024 together with message `refactor: drop default_app_config`. The baseline edit T023 is in that commit (research.md R3).

**Checkpoint**: `AppConfigParityTest` passes with unmodified literals. `KNOWN_DEPRECATIONS` is `()` once US1 has also landed. `rg -n "default_app_config" weni` prints nothing. Each of the fourteen `__init__.py` files is 0 bytes.

---

## Phase 5: Polish & Cross-Cutting Concerns

**Purpose**: AC-4 and the diff guard. No further production edits.

- [X] T025 Run the django-upgrade check from `specs/002-django-removed-apis/quickstart.md` section 2 with django-upgrade 1.33.0: `django-upgrade --target-version 5.2 --skip django_urls` on the five `urls.py` files and the fourteen `__init__.py` files. Expected: no `Rewriting` line, exit 0, and `git diff --exit-code` on those files exits 0. Do not drop `--skip django_urls`. On 1.33.0 the unfiltered command rewrites four patterns to `path()` and exits 1; discard that output (research.md R1).
- [X] T026 Run the source guards in `specs/002-django-removed-apis/quickstart.md` section 1. `rg -n "django\.conf\.urls import .*\burl\b|default_app_config" weni` prints nothing. `git diff` of `pyproject.toml`, `poetry.lock`, `weni/utils/tests.py`, `ci/weni_ci/settings.py`, `ci/weni_ci/tests.py`, and `ci/weni_ci/known_failures.py` is empty. `git diff -- weni/grpc` names only the seven `__init__.py` files. No `pytz` line changes. The spec diff guard prints nothing once `BASE` is the merge-base with a `main` that contains spec 001; until then, use the merge-base with the commit that introduced spec 001.
- [ ] T027 Run `specs/002-django-removed-apis/quickstart.md` section 3 inside the Flows checkout: `poetry run python manage.py test --keepdb --noinput weni.utils.tests weni_ci.tests`. Expected: `UrlRoutesParityTest`, `AppConfigParityTest`, `DeprecationBaselineTest`, and `WarningFilterTest` pass. The pull request's `lint` and `tests` jobs are the full proof. Do not push a tag.

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies. Stop if spec 001 is absent.
- **Foundational (Phase 2)**: Depends on T001. Blocks story work only as a reminder of files that stay untouched. It does not produce code.
- **User Story 1 (Phase 3)**: Starts after T002. Does not depend on US2.
- **User Story 2 (Phase 4)**: Starts after T002. Does not depend on US1 for the `__init__.py` files. The suite stays green if US2 lands first, as long as T023 keeps any `url()` rows US1 has not removed yet.
- **Polish (Phase 5)**: Depends on T008 and T023 both having landed, so `KNOWN_DEPRECATIONS` is `()` and every touched file is in its final form.

### User Story Dependencies

- **User Story 1 (P1)**: Independent of US2 except for `ci/weni_ci/deprecations.py`.
- **User Story 2 (P2)**: Independent of US1 except for that same file. T008 and T023 must not run at the same time. They edit one module. Each deletes only its own rows, so either order leaves a green suite.

### Within Each User Story

- T003–T007 touch different files and can run together. T008 is the same commit, not a later pull request.
- T009–T022 touch different files and can run together. T023 and T024 are the same commit as those fourteen files.
- No new tests are written before or after the edits. The existing parity tests are the check, and they must not be edited to make a `path()` conversion pass.

### Parallel Opportunities

- T003, T004, T005, T006, and T007 can run in parallel.
- T009 through T022 can run in parallel with each other and with T003–T007 (different files).
- T008 and T023 cannot run in parallel with each other.
- T024 (`CHANGELOG.md`) can be written in parallel with T009–T022, and is committed with them.

---

## Parallel Example: User Story 1

```bash
# Five URL modules, different files:
Task: "re_path in weni/auth/urls.py, keep r\"^oidc/\""
Task: "re_path in weni/s3/urls.py, keep r\"^file/(?P<path>[\\w\\-./]+)$\""
Task: "re_path in weni/ticketer_queues/urls.py, keep r\"ticketer_queues$\""
Task: "re_path in weni/channel_stats/urls.py, keep r\"^channel_stats$\""
Task: "re_path in weni/analytics_api/urls.py, keep r\"^analytics/contacts/$\""

# Then, in the same commit, not in parallel with a US2 edit of the same file:
Task: "Drop the five RemovedInDjango40Warning rows in ci/weni_ci/deprecations.py"
```

---

## Parallel Example: User Story 2

```bash
# Fourteen package markers, different files. Each becomes 0 bytes:
Task: "Empty weni/orgs_api/__init__.py"
Task: "Empty weni/channel_stats/__init__.py"
Task: "Empty weni/auth/__init__.py"
Task: "Empty weni/template_message/__init__.py"
Task: "Empty weni/analytics_api/__init__.py"
Task: "Empty weni/ticketer_queues/__init__.py"
Task: "Empty weni/s3/__init__.py"
Task: "Empty weni/grpc/core/__init__.py"
Task: "Empty weni/grpc/org/__init__.py"
Task: "Empty weni/grpc/user/__init__.py"
Task: "Empty weni/grpc/flow/__init__.py"
Task: "Empty weni/grpc/statistic/__init__.py"
Task: "Empty weni/grpc/channel/__init__.py"
Task: "Empty weni/grpc/classifier/__init__.py"

# Same commit:
Task: "Drop the twelve RemovedInDjango41Warning rows in ci/weni_ci/deprecations.py"
Task: "Add the Changed bullet under ## [Unreleased] in CHANGELOG.md"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1 and Phase 2.
2. Complete Phase 3 (T003–T008) as one commit.
3. **STOP and VALIDATE**: `UrlRoutesParityTest` passes with no diff in `weni/utils/tests.py`. The five `url()` warnings are errors. The twelve app-config warnings still print.
4. This commit is a green increment. It is not the whole pull request: Django 4.1 still removes `default_app_config`.

### Incremental Delivery

1. Setup + Foundational. No production diff.
2. User Story 1 → one commit → route parity green (MVP).
3. User Story 2 → one commit → app-config parity green, baseline empty, changelog bullet present.
4. Polish → django-upgrade exit 0, diff guard empty, `weni.utils.tests` and `weni_ci.tests` green.
5. Open the pull request only against a `main` that contains spec 001. Do not tag.

### Parallel Team Strategy

1. One person confirms T001 and T002.
2. Then the five `urls.py` edits and the fourteen `__init__.py` edits can proceed at once.
3. One person owns `ci/weni_ci/deprecations.py`, applying T008 and T023 in either order but not at the same time, and commits each with the emitters it removes.

---

## Notes

- [P] tasks are different files. `ci/weni_ci/deprecations.py` is the only shared file, and T008 and T023 are not [P].
- Do not convert any of the five patterns to `path()`. django-upgrade 1.33.0 will, if `--skip django_urls` is omitted.
- 0-byte `__init__.py` is required. A newline-only file fails `lint`.
- Commit messages: `refactor: replace url with re_path` and `refactor: drop default_app_config`. Both are under 50 characters.
