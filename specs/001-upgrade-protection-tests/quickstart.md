# Quickstart: Django upgrade protection tests and PR CI

**Date**: 2026-12-15
**Spec**: [spec.md](spec.md)
**Plan**: [plan.md](plan.md)

The proof that this feature is done is a green `lint` and `tests` run on its pull request. The commands below are how the author checks the same things before and after opening it. They are checks, not the implementation.

## Diff guard

From the repository root, against the branch's merge base:

```sh
git diff --name-only origin/main...HEAD
```

Every printed path must be inside this list (spec FR-012):

- `.github/workflows/ci.yml`
- `ci/`
- `weni/utils/tests.py`
- `weni/internal/msgs/tests/tests.py`
- `specs/001-upgrade-protection-tests/`
- `.specify/feature.json`

Any other path fails the check. `pyproject.toml`, `poetry.lock`, and `CHANGELOG.md` must not appear. This is the whole guard: it does not need a second script.

## What the pull request description records

The base commit of the capture, and the versions of Django, `pytz`, `django-timezone-field`, and the Flows commit SHA used to produce the literals (spec FR-013).

## CI, which is the supported run

1. Push the branch and open the pull request. Both jobs start on `pull_request`.
2. `lint` is green when the hooks in `.pre-commit-config.yaml` pass on the changed files. See [contracts/ci-workflow.md](contracts/ci-workflow.md).
3. The first `tests` runs use an empty `KNOWN_FAILURES`. Failures that show up three times, with the same outcome, are added to the baseline with a reason and a follow-up. An id that changes outcome across the three runs is added as `FLAKY`. The procedure and the fields are in [research.md](research.md) and [data-model.md](data-model.md).
4. The pull request is ready when a run after that fill is green: the summary's `unexpected` and `stale` lists are empty, and the parity tests and `weni_ci.tests` have no baseline entries.

`workflow_dispatch` with input `flows_ref` runs the same `tests` job against another Flows ref. It is how a later spec tries the stage-1 branch before changing `FLOWS_REF_DEFAULT`.

## Local run

Use this to debug a red job. GitHub Actions remains the run that closes the spec, because it has the PostGIS and Redis services.

Prerequisites: a clone of `weni-ai/flows` at `main`, Python 3.11, Poetry 2.2.0, PostgreSQL with PostGIS, and Redis, matching the versions in spec FR-002.

In the Flows clone, with this repository checked out next to it:

```sh
poetry install
poetry run pip install --no-deps --force-reinstall ../rapidpro-apps
ln -sf temba/settings.py.dev temba/settings.py
export PYTHONPATH="$PWD/../rapidpro-apps/ci"
export DJANGO_SETTINGS_MODULE=weni_ci.settings
poetry run python manage.py migrate
poetry run python manage.py test --keepdb --noinput --verbosity=2
```

The focused modules, once they exist:

```sh
poetry run python manage.py test --keepdb weni.utils.tests weni.internal.msgs.tests.tests weni_ci.tests
```

Expected on a finished branch: the install guard's `direct_url.json` (print it locally the same way the job does) points at this checkout, the three focused modules pass, and the full run's `unexpected` and `stale` lists are empty. A known failure prints under `expected` and does not fail the process.

## Rollback check

Reverting the merge commit restores the repository to a tree with no `ci.yml` and no parity tests. No migration is involved, and the published package is untouched. Confirm with the diff guard on the revert: it deletes only paths from the list above.
