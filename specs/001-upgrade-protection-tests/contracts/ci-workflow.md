# Contract: `.github/workflows/ci.yml`

**Date**: 2026-12-15
**Spec**: [../spec.md](../spec.md)

This is a repository process contract. It is not a package interface and has no SemVer impact (spec Contracts). Later specs of this repository rely on the job names, the ref default, and the exit behavior.

## Triggers

| Event | Behavior |
|-------|----------|
| `pull_request` | Runs `lint` and `tests`. Flows ref is `FLOWS_REF_DEFAULT`. |
| `push` to `main` | Same. |
| `workflow_dispatch` with input `flows_ref` | Same jobs. `tests` checks out Flows at `flows_ref` instead of the default. `lint` ignores the input. |

No other event, and not `pull_request_target`.

## Workflow-level constants

| Name | Value | Used by |
|------|-------|---------|
| `FLOWS_REF_DEFAULT` | `main` | `tests` checkout ref, unless `inputs.flows_ref` is set |
| `LINT_TIMEOUT_MINUTES` | `15` | `lint.timeout-minutes` |
| `TESTS_TIMEOUT_MINUTES` | `60` | `tests.timeout-minutes` |

`permissions` is `contents: read`. The concurrency group is `ci-${{ github.workflow }}-${{ github.ref }}` with `cancel-in-progress: true`.

## Job `lint`

| | |
|--|--|
| Runner | `ubuntu-latest`, Python 3.11 |
| Checkout | this repository, `fetch-depth: 0` |
| Command | `pip install pre-commit==2.20.0`, then `pre-commit run --from-ref <base> --to-ref <head>` |
| Base | `pull_request.base.sha`, or `github.event.before` on a push |
| Head | `pull_request.head.sha`, or `github.sha` on a push |
| Pass | every hook in `.pre-commit-config.yaml` exits 0 and modifies no file |
| Fail | a hook fails, a hook rewrites a file, or the base SHA is the all-zero SHA or is not in the fetched history |

The job carries no `black` or `flake8` version, argument, or ignore of its own.

## Job `tests`

Runs in the Flows checkout. Environment and services are spec FR-002: Python 3.11, Poetry 2.2.0, PostgreSQL 15, PostGIS 3.5, Redis 7, the apt packages, the `iso639` git install, `poetry install`, the `settings.py.dev` symlink, then the force-reinstall of this repository.

| Step | Pass condition |
|------|----------------|
| Checkout Flows | The ref resolves. The log prints the full SHA. No fallback ref. |
| Install this tree | `pip install --no-deps --force-reinstall <checkout>` exits 0. |
| Install guard | `weni_rp_apps-*.dist-info/direct_url.json` has a `file://` `url` of the checkout and `dir_info.editable` is not true. The log prints the file body and `django.get_version()`. |
| Migrate and test | `DJANGO_SETTINGS_MODULE=weni_ci.settings`, `PYTHONPATH=<checkout>/ci`, `manage.py migrate`, then `manage.py test --keepdb --noinput --verbosity=2` with no labels. |

The test command exits 0 only when `compare_outcomes` returns no unexpected failures and no stale entries (see [baselines.md](baselines.md)). A timeout at 60 minutes fails the job. The job does not retry.

## Log lines the tests job prints

In this order: Flows ref, Flows SHA, Django version, installed `weni-rp-apps` version, `direct_url.json` body, number of test modules, number of tests, then the summary lists `expected`, `unexpected`, and `stale`. `--verbosity=2` prints each test id and its outcome.

## Status checks

The check names are the job names `lint` and `tests`. They do not include the Flows ref, so changing `FLOWS_REF_DEFAULT` does not rename a required check.
