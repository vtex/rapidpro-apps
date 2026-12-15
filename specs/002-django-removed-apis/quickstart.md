# Quickstart: Replace Django 4.0 and 4.1 APIs removed from weni-rp-apps

**Date**: 2026-12-15
**Spec**: [spec.md](spec.md)
**Plan**: [plan.md](plan.md)

Validation guide. The edits themselves are the five `urls.py` replacements, the fourteen empty `__init__.py` files, the empty `KNOWN_DEPRECATIONS` tuple and the changelog bullet described in the spec. This file does not repeat them.

## Prerequisites

- The branch contains `specs/001-upgrade-protection-tests` (the parity tests, `ci/weni_ci/` and `.github/workflows/ci.yml`). On 2026-12-15 that is true of `feat/flows-spec-26-counterpart` at `5facd626` and false of `origin/main` at `133f618`. Do not open the pull request against a `main` that lacks spec 001.
- A Flows checkout and the spec 001 `tests` environment (Python 3.11, Poetry, PostgreSQL 15 + PostGIS 3.5, Redis 7). The commands below that call `manage.py` run inside that checkout, with this package installed the way the `tests` job installs it.
- `django-upgrade` 1.33.0 available on `PATH` for the local check only. Do not add it to `pyproject.toml` or `poetry.lock`.
- `rg` for the source guards.

## 1. Source guards

From the repository root:

```sh
rg -n "django\.conf\.urls import .*\burl\b|default_app_config" weni
```

Prints nothing.

```sh
git diff -- pyproject.toml poetry.lock
git diff -- weni/utils/tests.py ci/weni_ci/settings.py ci/weni_ci/tests.py ci/weni_ci/known_failures.py
```

Both print nothing. `git diff -- weni/grpc` names only:

```text
weni/grpc/channel/__init__.py
weni/grpc/classifier/__init__.py
weni/grpc/core/__init__.py
weni/grpc/flow/__init__.py
weni/grpc/org/__init__.py
weni/grpc/statistic/__init__.py
weni/grpc/user/__init__.py
```

The diff guard from the spec, with `BASE=$(git merge-base origin/main HEAD)` once spec 001 is on `main`, prints nothing. Until then, use the merge-base with the commit that introduced spec 001, not with today's `origin/main`, or the guard will list spec 001's own files.

## 2. django-upgrade

```sh
django-upgrade --target-version 5.2 --skip django_urls \
  weni/auth/urls.py weni/s3/urls.py weni/ticketer_queues/urls.py \
  weni/channel_stats/urls.py weni/analytics_api/urls.py \
  weni/auth/__init__.py weni/s3/__init__.py weni/ticketer_queues/__init__.py \
  weni/channel_stats/__init__.py weni/analytics_api/__init__.py \
  weni/orgs_api/__init__.py weni/template_message/__init__.py \
  weni/grpc/core/__init__.py weni/grpc/org/__init__.py weni/grpc/user/__init__.py \
  weni/grpc/flow/__init__.py weni/grpc/statistic/__init__.py \
  weni/grpc/channel/__init__.py weni/grpc/classifier/__init__.py
echo "exit=$?"
git diff --exit-code -- \
  weni/auth/urls.py weni/s3/urls.py weni/ticketer_queues/urls.py \
  weni/channel_stats/urls.py weni/analytics_api/urls.py \
  weni/auth/__init__.py weni/s3/__init__.py weni/ticketer_queues/__init__.py \
  weni/channel_stats/__init__.py weni/analytics_api/__init__.py \
  weni/orgs_api/__init__.py weni/template_message/__init__.py \
  weni/grpc/core/__init__.py weni/grpc/org/__init__.py weni/grpc/user/__init__.py \
  weni/grpc/flow/__init__.py weni/grpc/statistic/__init__.py \
  weni/grpc/channel/__init__.py weni/grpc/classifier/__init__.py
```

Expected: the upgrade command prints no `Rewriting` line, `exit=0`, and `git diff --exit-code` prints nothing and exits 0. On 1.33.0, dropping `--skip django_urls` rewrites four `urls.py` files and exits 1. That run is not the check. Do not keep its output.

## 3. Tests

Inside the Flows checkout, spec 001 environment:

```sh
poetry run python manage.py test --keepdb --noinput \
  weni.utils.tests weni_ci.tests
```

Expected: `UrlRoutesParityTest`, `AppConfigParityTest`, `DeprecationBaselineTest` and `WarningFilterTest` pass. `weni/utils/tests.py` was not edited, so a pass means the captured route and app-config literals still match.

The pull request's `lint` and `tests` jobs are the full proof (the whole suite, not only these two modules). Both are green.

## 4. Changelog

`CHANGELOG.md` has a `### Changed` section under `## [Unreleased]` with one bullet for this replacement. `pyproject.toml` still says `2.13.2`. No tag is pushed from this branch.
