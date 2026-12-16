# Implementation Plan: Replace Django 4.0 and 4.1 APIs removed from weni-rp-apps

**Branch**: `002-django-removed-apis` | **Date**: 2026-12-15 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `/specs/002-django-removed-apis/spec.md`

## Summary

Replace `django.conf.urls.url` with `django.urls.re_path` in five URL modules, keeping each regex, and delete `default_app_config` from fourteen package `__init__.py` files. The same change removes the seventeen matching rows from `KNOWN_DEPRECATIONS`, so the filters spec 001 already installed treat those warnings as errors. Route literals and app-config literals are not edited. No dependency, no `pytz` edit, no gRPC service edit, no version tag.

The working tree this plan was written from is `feat/flows-spec-26-counterpart`, which already contains spec 001. The feature name above is the spec's branch id, not that git branch.

## Technical Context

**Language/Version**: Python 3.11 in CI (Flows CI). The package still declares `>=3.10,<3.13`. Runtime Django is 3.2.25 from the Flows lockfile.

**Primary Dependencies**: None added. `django-upgrade` 1.33.0 is a local check only (`--target-version 5.2 --skip django_urls`). `black` 23.3.0 and `flake8` 6.0.0 stay pinned in `.pre-commit-config.yaml`.

**Storage**: None. No migration. `KNOWN_DEPRECATIONS` is a source constant in `ci/`, which is not in the wheel.

**Testing**: `manage.py test` inside the Flows checkout from spec 001: `weni.utils.tests` and `weni_ci.tests`, plus the full `tests` job on the pull request. `UrlRoutesParityTest` and `AppConfigParityTest` are not modified.

**Target Platform**: The package inside Weni Flows on Django 3.2. The proof is the spec 001 GitHub Actions jobs.

**Project Type**: Library (Django apps published as `weni-rp-apps`).

**Performance Goals**: Zero additional requests and zero additional resolver work at the host's existing production peak. `url` on Django 3.2 already returns `re_path` with the same arguments.

**Constraints**: The five regexes stay byte-for-byte. No `path()` conversion and no new converter on those calls. Diff limited to the spec's diff guard. `pyproject.toml` version stays `2.13.2` in this change. Spec 001 must be in the branch before the suite can prove AC-1 through AC-3.

**Scale/Scope**: Five `urls.py` files, fourteen `__init__.py` files, `ci/weni_ci/deprecations.py`, one changelog bullet. Seventeen baseline rows removed (5 + 12). The two uninstalled gRPC packages have no baseline row.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

Checked against `.specify/memory/constitution.md` v1.0.0 before research. The spec's Constitution Alignment is the source for the exceptions; this gate does not add any.

| Principle | Gate | Result |
|-----------|------|--------|
| I. Version Control and Review | One pull request, well under 2,000 lines, `lint` and `tests` green. | Pass. The pull request waits until spec 001 is on `main`, or is stacked on the branch that contains it. |
| II. Security and Secrets | No secret. `django-upgrade` is not a project dependency. | Pass. |
| III. Never Trust the Client | No new input. Existing view checks stay. | Pass. |
| IV. Explicit, Scoped Authorization | No permission or verb change. | Pass. `TicketerQueuesEndpoint` still has no `permission_classes`; the spec records that as existing code this change does not touch. |
| V, VI | No new application log or Sentry field. The Observability Plan names the CI identifiers. | Pass. |
| VII, VIII | No new outbound call, timeout or retry. | Pass. |
| IX. Scalability and Peak Load | Peak stated below. The package stays stateless. | Pass. |
| X, XI | No migration. Patch, backward compatible on Django >= 3.2. | Pass. |
| XII. Verification Integrity | Parity tests are not edited and do not mock the resolver or the registry. The baseline only shrinks. | Pass. |
| XIII. Tests Exercise Flows | Route parity uses the real URLconf. App parity uses the real registry. | Pass. |
| XIV, XV, XVI | English, direct replacement, no new literal or `ready()` hook. | Pass. |
| XVII. Contained Changes | quickstart.md holds the diff guard. | Pass. |
| XVIII, XIX | Origin section is in the spec. No Product Spec, so no divergence is possible. | Pass. |
| XX, XXI | Two conventional commits, each taking its own baseline rows. One Changed bullet under Unreleased. No tag in this pull request. | Pass. |

No gate fails. Complexity Tracking stays empty.

*Re-checked after Phase 1 (2026-12-15).* The contracts restate the route regexes, the app-config identity and the empty baseline. They add no package interface. The data model persists nothing. The quickstart's guards are the spec's AC checks. The gate still passes.

## Project Structure

### Documentation (this feature)

```text
specs/002-django-removed-apis/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── url-patterns.md
│   ├── app-config.md
│   └── deprecation-baseline.md
├── checklists/
│   └── requirements.md
└── tasks.md             # /speckit-tasks, not created here
```

### Source Code (repository root)

```text
weni/auth/urls.py                      # re_path + include from django.urls
weni/s3/urls.py                        # re_path, same regex
weni/ticketer_queues/urls.py           # re_path, same regex
weni/channel_stats/urls.py             # re_path, same regex
weni/analytics_api/urls.py             # re_path, same regex
weni/{auth,s3,ticketer_queues,channel_stats,analytics_api,orgs_api,template_message}/__init__.py
weni/grpc/{core,org,user,flow,statistic,channel,classifier}/__init__.py
                                       # zero-byte; default_app_config deleted
ci/weni_ci/deprecations.py             # KNOWN_DEPRECATIONS = ()
CHANGELOG.md                           # Unreleased / Changed
```

Unchanged, and checked as unchanged: `weni/utils/tests.py`, `ci/weni_ci/settings.py`, `ci/weni_ci/tests.py`, every `apps.py`, `pyproject.toml`, `poetry.lock`.

**Structure Decision**: The URL modules and package markers stay where they are. There is no new module. `ci/weni_ci/deprecations.py` remains the only baseline, now empty, so `settings.py` does not grow a second list.

## Complexity Tracking

None. The Constitution Check passes. The only recorded exception is the pre-existing `TicketerQueuesEndpoint` permission gap, which this change does not touch and does not justify as a new departure.

## Inherited Context

- Product Spec: none
- Engineering Spec: `specs/002-django-removed-apis/spec.md`

## Delivery Sequence

1. **Base contains spec 001** — parity tests, warning filters and `KNOWN_DEPRECATIONS` must already be in the branch. Today's `feat/flows-spec-26-counterpart` has them. `origin/main` (`133f618`) does not. Do not merge this pull request into a `main` that lacks them.
2. **`url()` → `re_path` and the five baseline rows** — one commit. The five regexes in [contracts/url-patterns.md](contracts/url-patterns.md). `_URL_MODULES` and its five entries leave `ci/weni_ci/deprecations.py` in that commit. Research R3: dropping the rows later, or earlier, makes `tests` red.
3. **`default_app_config` and the twelve baseline rows** — one commit. Fourteen `__init__.py` files become zero-byte (research R2). `_DEFAULT_APP_CONFIGS` and its twelve entries leave in that same commit. The `### Changed` bullet under `## [Unreleased]` rides this commit.
4. **Quickstart** — source guards, `django-upgrade --skip django_urls` (exit 0, no diff), then `weni.utils.tests` and `weni_ci.tests` inside the Flows checkout.
5. **Pull request** — `lint` and `tests` green. No tag, no `pyproject.toml` bump. The patch release is a later tag, as the spec's rollout describes.

**Cross-repository coordination**: none in this pull request. Flows is not edited. Flows pins the patch release only when the tag is cut, which is outside this change.

## Peak Load Plan

- Declared peak: the host's existing production peak for these routes, in the production hour Weni Flows already sizes for. Added work: 0. `django.conf.urls.url` on Django 3.2 already returns `re_path` with the same regex, view and name.
- How this plan sustains it: no new endpoint, task, process, cache key or in-process state. The resolver function does not change. Nothing is stored in the worker.
- How it is verified: `UrlRoutesParityTest` passes with unmodified literals, which fails if a `path()` conversion changed matching. There is no load test, because there is no new traffic.

## Observability Plan

- Structured logs added: none. The five `RemovedInDjango40Warning` lines and the twelve `RemovedInDjango41Warning` lines stop printing at startup.
- Correlation identifier: none added in the application. The CI run that proves the change is identified by `github.run_id` and `github.sha`. The `tests` job still prints the Flows commit SHA, the Django version and the install source of `weni-rp-apps` (spec 001).
- Error reports: no new Sentry event and no new identifier. An escalated warning fails the test with its category, message and module.
- Signals watched after rollout: `lint` and `tests` green on the pull request, then on `main`. A red `tests` job is the signal that a route literal moved, an app label moved, or a `weni.*` warning of either category came back. No production error rate is expected to move, because behavior does not.

## Rollout and Rollback Plan

- Rollout: merge the pull request after spec 001 is on `main`. No flag, no staging step, no tag in this pull request. The later patch tag (`2.13.3` if `2.13.2` is still current) moves the Changed bullet under that version heading and is what Flows pins. That tag is the existing PyPI workflow, not this plan's pull request.
- Backward compatibility window: both this source and 2.13.2 run on Django 3.2. Paths, names, kwargs and app labels do not change, so Flows can deploy either release without a call-site edit.
- Rollback: revert the merge commit. If the patch tag was already published, Flows pins the previous release again. No data migration runs in either direction.
- Migration reversibility: no schema change.
