# Implementation Plan: Django upgrade protection tests and PR CI for weni-rp-apps

**Branch**: `001-upgrade-protection-tests` | **Date**: 2026-12-15 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `/specs/001-upgrade-protection-tests/spec.md`

## Summary

Add the repository's first per-pull-request workflow and the tests that pin today's routing, app registration, and template-message timezone conversion before any Django API is replaced. The `tests` job checks out `weni-ai/flows` at `FLOWS_REF_DEFAULT` (`main`), installs this pull request's tree over the PyPI copy, and runs every `weni` test module plus `weni_ci.tests` through a settings overlay. The overlay loads the production `weni.*` app list and turns `RemovedInDjango40Warning` and `RemovedInDjango41Warning` from `weni` into errors, except a declared, shrinking deprecation baseline. Tests that already fail stay in the run and are listed in a shrinking known-failures baseline. No production code, dependency, or release changes.

## Technical Context

**Language/Version**: Python 3.11 in CI (Flows CI's version). The package still declares `>=3.10,<3.13`.

**Primary Dependencies**: The Flows lockfile at `FLOWS_REF` (Django 3.2.25 today), `black` 23.3.0 and `flake8` 6.0.0 through `.pre-commit-config.yaml`, `pre-commit` 2.20.0 (the floor declared in `pyproject.toml`). No dependency of `weni-rp-apps` is added or bumped.

**Storage**: PostgreSQL 15 + PostGIS 3.5 and Redis 7, as services of the `tests` job only. The package schema does not change. The two baselines are Python constants in `ci/`, which is not shipped in the wheel.

**Testing**: Django's `manage.py test` inside the Flows checkout, with `TembaTest` for the parity flow and `unittest` for the pure baseline comparison. The runner is `weni_ci.runner.WeniTestRunner`.

**Target Platform**: GitHub Actions `ubuntu-latest` for the proof. The package keeps running inside Weni Flows, unchanged.

**Performance Goals**: No runtime path changes, so no request or task target. Each CI job has a hard ceiling: lint 15 minutes, tests 60 minutes (see research.md, "Job ceilings").

**Constraints**: Diff limited to the paths in spec FR-012. Expected parity values are literals captured once, never computed in the test (FR-013). The runner must not pass `warnings=` to `unittest`, or the escalation filters are discarded (research.md, "Warning filters during the run").

**Scale/Scope**: One workflow, two jobs. The suite is the 26 existing test modules under `weni/` plus three new test modules (`weni.utils.tests`, `weni.internal.msgs.tests.tests`, `weni_ci.tests`). One Flows ref per run.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

Checked against `.specify/memory/constitution.md` v1.0.0 before research. The spec's Constitution Alignment is the source for the exceptions; this gate does not add any.

| Principle | Gate | Result |
|-----------|------|--------|
| I. Version Control and Review | The change enters through one pull request and adds the `lint` and `tests` runs the principle requires. | Pass. Marking them required stays a platform step (spec Rollout). |
| II. Security and Secrets | Workflow `permissions: contents: read`, trigger `pull_request` (not `pull_request_target`), no secrets. | Pass. The unpinned `iso639` git install is copied from Flows CI and recorded in the spec. |
| III. Never Trust the Client | `flows_ref` is used only as the `ref` of `actions/checkout` on a public repository, and only on `workflow_dispatch` (write access). | Pass. |
| IV. Explicit, Scoped Authorization | No permission or endpoint change. The new flow test keeps `CanCommunicateInternally` and covers refusal. | Pass. `IsAuthenticated` stays, per the spec's recorded exception. |
| V, VI | CI logs are specified in the Observability Plan. No application log or Sentry change. | Pass. |
| VII, VIII | No new outbound call in the package. The job ceilings bound the only new wait. No retry is added. | Pass. |
| IX. Scalability and Peak Load | Peak stated below. The package stays stateless. | Pass. |
| X, XI | No migration and no public contract change. | Pass. |
| XII. Verification Integrity | Full suite, install guard, no skips, stubs only at Celery and OIDC. | Pass, with the two shrinking baselines the spec justifies (FR-006, FR-008). |
| XIII. Tests Exercise Flows | Timezone parity enters through the real route. | Pass. |
| XIV, XV, XVI | English, one source for the app list and the linters, named ceilings and placeholders. | Pass. |
| XVII. Contained Changes | quickstart.md holds the diff guard. | Pass. |
| XVIII, XIX | Origin section already in the spec. No Product Spec, so no divergence is possible. | Pass. |
| XX, XXI | Conventional commits during implementation. No changelog entry. | Pass. |

No gate fails. Complexity Tracking stays empty.

*Re-checked after Phase 1 (2026-12-15).* The contracts describe the workflow and the two baselines; they add no package interface. The data model persists nothing. The quickstart's diff guard is the FR-012 check. The gate still passes.

## Project Structure

### Documentation (this feature)

```text
specs/001-upgrade-protection-tests/
├── plan.md              # This file
├── research.md          # Phase 0
├── data-model.md        # Phase 1
├── quickstart.md        # Phase 1
├── contracts/           # Phase 1
│   ├── ci-workflow.md
│   ├── baselines.md
│   └── parity-tests.md
├── checklists/
│   └── requirements.md
└── tasks.md             # Phase 2 (/speckit-tasks, not created here)
```

### Source Code (repository root)

```text
.github/workflows/ci.yml          # new: jobs lint and tests
ci/weni_ci/__init__.py            # new: import root, not shipped
ci/weni_ci/settings.py            # new: overlay
ci/weni_ci/runner.py              # new: WeniTestRunner
ci/weni_ci/baseline.py            # new: compare_outcomes, no Django import
ci/weni_ci/known_failures.py      # new: KNOWN_FAILURES
ci/weni_ci/deprecations.py        # new: KNOWN_DEPRECATIONS
ci/weni_ci/tests.py               # new: harness tests
weni/utils/tests.py               # new: route and app-config parity
weni/internal/msgs/tests/tests.py # was empty: timezone parity
```

**Structure Decision**: `ci/` sits beside `weni/` and outside the Poetry package list, so the overlay, the runner, and both baselines are never in the wheel. The parity tests live under `weni/` because the runner discovers test modules from the installed distribution's files (spec D-2). `deprecations.py` is its own module so the settings overlay and `DeprecationBaselineTest` share one constant.

## Complexity Tracking

None. The Constitution Check passes. The exceptions it relies on are already justified in the spec's Constitution Alignment.

## Inherited Context

- Product Spec: none
- Engineering Spec: `specs/001-upgrade-protection-tests/spec.md`

## Delivery Sequence

1. **Harness** — `ci/weni_ci/` with the overlay, the runner, `compare_outcomes`, both baselines (failures empty), and `weni_ci.tests`. Nothing else can be proven before this runs inside Flows.
2. **Literal capture, then parity tests** — run the capture described in research.md once, paste the literals, then add `weni/utils/tests.py` and the timezone test. Capturing after the tests exist would tempt the test to compute the value it asserts.
3. **Workflow** — `.github/workflows/ci.yml` with the install guard. The first `tests` run uses the empty failure baseline and will be red wherever the current suite fails. That run is the first of the three capture runs, not a failure of the harness.
4. **Fill `KNOWN_FAILURES`** — three `tests` runs (spec D-5). Only then is the pull request expected to be green.
5. **Diff guard and the pull request description** — the quickstart command, plus the base commit and the Django, `pytz`, `django-timezone-field`, and Flows versions used for the capture (FR-013).

**Cross-repository coordination**: none. Flows is consumed at `main` and is not modified. No release of `weni-rp-apps` is cut.

## Peak Load Plan

- Declared peak: production peak is unchanged, because no runtime path, endpoint, task, or persisted state is added. The new load is one `lint` run and one `tests` run per pushed commit on a pull request and per push to `main`.
- How this plan sustains it: a workflow `concurrency` group keyed by ref cancels the previous run of that ref. `timeout-minutes` is 15 for `lint` and 60 for `tests`. The Poetry virtualenv is cached on `flows/poetry.lock`; the pull request's package is force-reinstalled after the cache restore, so the cache cannot serve the PyPI copy.
- How it is verified: the workflow file contains those three limits, and the pull request's green run is the check. There is no load test, because there is no production traffic to measure.

## Observability Plan

- Structured logs added: none in the package. The `tests` job prints, in order, the Flows ref and resolved SHA, `django.get_version()`, the installed `weni-rp-apps` version, the `direct_url.json` body, the count of test modules and tests, and the three baseline lists from spec Observability.
- Correlation identifier: the GitHub Actions run id (`github.run_id`) together with the head SHA (`github.sha`). Both are in the run URL. No application correlation id is added.
- Error reports: an escalated warning fails the test with its category, message, and module. No Sentry context is added.
- Signals watched after rollout: `lint` and `tests` green on `main`. A red run is the signal that a pull request broke the pinned behavior or added a deprecation. Nothing is deployed, so there is no production error rate to watch.

## Rollout and Rollback Plan

- Rollout: merge the pull request. No staging, no production deploy, no release. An admin then marks `lint` and `tests` required on `main` (spec Rollout, step 2).
- Backward compatibility window: the published package stays 2.13.2. Flows does not change its pin.
- Rollback: revert the merge commit. If step 2 of the spec's rollout already happened, remove the required checks first so the revert itself can merge.
- Migration reversibility: no schema change. `manage.py migrate` in the job only applies migrations that already ship, and only to the CI database, which is destroyed with the runner.
