# Research: Django upgrade protection tests and PR CI

**Date**: 2026-12-15
**Spec**: [spec.md](spec.md)

Every item the spec left to the plan is resolved here. Nothing remains as NEEDS CLARIFICATION.

## Job ceilings

- **Decision**: `LINT_TIMEOUT_MINUTES` is 15 and `TESTS_TIMEOUT_MINUTES` is 60, both workflow-level env entries. Each job sets `timeout-minutes` from that env with `fromJSON`. If Actions rejects the expression, the same integer is written literally in `timeout-minutes` and the env stays as the printed name.
- **Rationale**: Lint runs pre-commit on the changed files only, so 15 minutes covers a cold tool install. The tests job installs the Flows lockfile (the slow part; the virtualenv is cached on `poetry.lock`) and then the `weni` suite, which is 26 modules rather than the four Flows shards. Sixty minutes is a hard ceiling for one attempt, not a duration target. A hang past it is a failed run.
- **Alternatives considered**: No ceiling, matching Flows CI today. Rejected: the spec requires a named bound. A 30-minute tests ceiling. Rejected: a cold Poetry install of Flows plus PostGIS startup can consume most of that before the suite starts.

## Placeholder settings the overlay defines

- **Decision**: `ci/weni_ci/settings.py` defines only the settings below, after importing `temba.settings_ci`. Each string that is never a real secret uses the constant `CI_PLACEHOLDER = "weni-ci-placeholder"`. Each URL that must never be contacted uses `CI_UNUSED_ORIGIN = "https://weni-ci.invalid"`.

  | Setting | Value | Why it is required | Why this value |
  |---------|-------|--------------------|----------------|
  | `INFINITY_PLAN` | `"infinity"` | `weni/internal/orgs/views.py` and `weni/grpc/org/services.py` compare a plan to it, and the org tests read it | Literal in Flows `temba/settings.py.prod` |
  | `ROUTER_PHONE_NUMBER_ID` | `"0"` | Channel serializers reject this id | Default in `settings.py.prod` |
  | `DISABLED_CHANNELS_INTEGRATIONS` | `()` | `weni/internal/channel/views.py` tests membership | Prod default is an empty list |
  | `CONNECT_BASE_URL` | `CI_UNUSED_ORIGIN` | `weni/internal/clients/base.py` reads it when a client is constructed | Not a routable host |
  | `COURIER_S3_ENDPOINT` | `CI_UNUSED_ORIGIN` | `weni/s3/services.py` calls `rstrip` on it | Same |
  | `FIXED_SUPER_ACCESS_TOKEN` | `CI_PLACEHOLDER` | `weni/success_orgs/views.py` compares the token | Not a credential |
  | `SECRET_KEY_CHECK_LEGACY_USER` | `CI_PLACEHOLDER` | `weni/auth/views.py` compares the bearer token | Not a credential |
  | `OIDC_RP_CLIENT_ID` | `CI_PLACEHOLDER` | Auth views and `weni/internal/clients/authenticators.py` | Not a credential |
  | `OIDC_RP_CLIENT_SECRET` | `CI_PLACEHOLDER` | Same | Not a credential |
  | `OIDC_OP_TOKEN_ENDPOINT` | `CI_UNUSED_ORIGIN + "/token"` | Same | Not contacted: the flow test stubs OIDC |
  | `OIDC_OP_USER_ENDPOINT` | `CI_UNUSED_ORIGIN + "/user"` | `weni/auth/views.py` | Same |
  | `GRPC_FRAMEWORK` | `{"ROOT_HANDLERS_HOOK": "weni.grpc.core.urls.grpc_handlers"}` | `django_grpc_framework.test` calls the hook; the library falls back to `ROOT_URLCONF.grpc_handlers`, which Flows does not have | Prod value. `SERVER_INTERCEPTORS` is left unset so the library default `None` applies |
  | `AUTHENTICATION_BACKENDS` | existing tuple plus `"weni.auth.backends.WeniOIDCAuthenticationBackend"` | Prod adds it for `weni.auth` | String only; imported when auth runs |
  | `OIDC_DRF_AUTH_BACKEND` | the same path | Prod sets it next to the backend | String only |

- **Rationale**: These are the settings `weni` reads that `temba/settings.py.dev` and `temba/settings_ci.py` do not define. Django or Flows already provides `EMAIL_PORT`, `EMAIL_HOST`, `LANGUAGES`, `LOGIN_REDIRECT_URL`, `DEFAULT_BRAND`, `SECRET_KEY`, `TESTING`, and `WENI_DOMAINS`. `ANNOUNCEMENT_*` and `HOTJAR_ID` are read only by `weni/templates/context_processors.py`, which is not registered in the dev template settings and has no test. `OIDC_OP_AUTHORIZATION_ENDPOINT`, `OIDC_OP_JWKS_ENDPOINT`, and `OIDC_EXEMPT_URLS` are not read at import: `mozilla_django_oidc.urls` loads its view classes through `import_from_settings` with defaults. Adding them would widen the overlay past what the suite loads.
- **Alternatives considered**: Importing `settings.py.prod`. Rejected in spec D-6: it requires production secrets and mutates dicts shared with `settings_common`. Defining every candidate from the spec's survey, including the announcement settings. Rejected: those names are not read during app loading or by any current test.

## Install guard and direct_url.json

- **Decision**: The step runs `poetry run pip install --no-deps --force-reinstall "$GITHUB_WORKSPACE/rapidpro-apps"` in the Flows checkout, then reads `weni_rp_apps-*.dist-info/direct_url.json`. The job passes only when `url` is a `file://` URL whose path is the checkout's real path, and `dir_info.editable` is not true. Any other shape, including an `https://pypi.org` URL, fails the job.
- **Rationale**: Verified on 2026-12-15 by installing this tree with `pip install --no-deps` into an empty virtualenv. The file was `{"dir_info": {}, "url": "file:///Users/marcell.bento/rapidpro-apps"}`. `--no-deps` keeps the Flows lockfile. `--force-reinstall` replaces the files of 2.13.2 inside the shared `site-packages/weni/` directory. An editable install is rejected because spec D-1 showed it is shadowed by that directory.
- **Alternatives considered**: Comparing the installed version string to `pyproject.toml`. Rejected: both are 2.13.2, so the version cannot tell the pull request from PyPI. Trusting `pip show` Location alone. Rejected: the location is the shared `site-packages` either way; only `direct_url.json` records the source.

## Lint comparison base

- **Decision**: The lint job checks out with `fetch-depth: 0`. On `pull_request` it runs `pre-commit run --from-ref <pull_request.base.sha> --to-ref <pull_request.head.sha>`. On a push to `main` it uses `github.event.before` and `github.sha`. The tool is `pre-commit==2.20.0`, and it runs every hook in `.pre-commit-config.yaml` with the versions and arguments from that file. If `github.event.before` is the all-zero SHA or is not in the history, the job fails and prints that SHA. It does not skip.
- **Rationale**: `pre-commit run --from-ref` needs both commits present. A default checkout of depth 1 has neither the pull request base nor the previous main SHA. The zero SHA is what Actions sends when the branch has no previous commit, and linting nothing would hide a broken tree (Principle XII).
- **Alternatives considered**: `fetch-depth: 2` on push and a second fetch of the base on pull requests. Rejected: two mechanisms for one requirement. Skipping lint when the base is missing. Rejected above.

## Warning filters during the run

- **Decision**: The overlay installs the filters at settings import, escalation first and the deprecation baseline second, because `warnings.filterwarnings` inserts at the front and the last matching filter wins. `WeniTestRunner` does not pass `warnings` to the unittest runner, and the workflow does not set `PYTHONWARNINGS` or `-W`.
- **Rationale**: Django 3.2's `DiscoverRunner.get_test_runner_kwargs` does not pass `warnings`. With `TextTestRunner.warnings is None`, `unittest.runner` enters `warnings.catch_warnings()` without calling `simplefilter`, so the filters copied at entry stay active for the whole run. `simplefilter("default")`, which unittest applies when `warnings` is the string `"default"`, would insert a catch-all in front of the escalation and silence it. The canaries in `WarningFilterTest` depend on the filters still being in force while tests run.
- **Alternatives considered**: Installing the filters inside the runner's `setup_test_environment`. Rejected: that runs after `django.setup()`, and the `url()` and `default_app_config` warnings are emitted during setup (spec FR-003, same reason as Flows 024 FR-019). The filters have to be in place before the app registry populates, which settings import is.

## How a known failure stays green

- **Decision**: `WeniTestRunner` overrides `suite_result`. It returns the count from `weni_ci.baseline.compare_outcomes`, not `len(result.failures) + len(result.errors)`.
- **Rationale**: Django 3.2's `DiscoverRunner.suite_result` returns that sum, and the `test` command exits non-zero on it. A known failure sits in `result.failures` or `result.errors`, so the default exit code would reject the baseline the spec requires. `compare_outcomes` counts an outcome the baseline does not expect, a baseline entry that passed or is absent, a skip, and an unexpected success. It does not count a `FAIL` or `ERROR` entry that failed as declared, nor a `FLAKY` entry that failed or passed. Skips are never accepted: the baseline has no `SKIP` outcome.
- **Alternatives considered**: Removing known failures from the result before `suite_result`. Rejected: it hides them from the `--verbosity=2` list. The spec wants them printed and accepted, not deleted.

## Reading the production app list

- **Decision**: Parse `temba/settings.py.prod` with `ast`. Collect string constants from every `INSTALLED_APPS += (...)` tuple, in order, and keep those that start with `weni.`. Ignore `If` nodes, so the `DISABLE_OIDC` branch is not applied. Raise `ImproperlyConfigured` when the result is empty or the file does not parse. Then drop the `weni.*` entries that `settings.py.dev` added and append the collected list, with `django_grpc_framework` and `mozilla_django_oidc` inserted immediately before it when they are absent.
- **Rationale**: At the surveyed Flows `main`, the production tuple is one `AugAssign` of a `Tuple` of string constants (spec Current State, lines 236-253 of `settings.py.prod`). `ast` does not execute the file, so it does not need `SECRET_KEY` and cannot mutate `RETENTION_PERIODS`. Putting both prerequisites before the whole `weni` list still puts them before `weni.auth.ready()`, which imports `mozilla_django_oidc.urls`.
- **Alternatives considered**: A copied list. Rejected in spec D-6. Executing the file. Rejected in spec D-6.

## gRPC apps that production does not install

- **Decision**: The overlay installs only the `weni.*` names found in `settings.py.prod`. It does not add `weni.grpc.channel` or `weni.grpc.classifier`. Their test modules still run (spec D-2). `weni.grpc.core.urls.grpc_handlers` imports both apps' handlers, so a test that calls the hook may error. That error is classified during the D-5 capture as "app not installed" and listed in `KNOWN_FAILURES`. It is not a reason to install the apps.
- **Rationale**: Installing them would test a process that production does not run. The baseline exists for exactly this kind of current failure.
- **Alternatives considered**: Adding the two apps so their tests pass. Rejected: it diverges from the production list the spec makes the source of truth.

## Literal capture

- **Decision**: One capture run, before the parity tests are committed. Inside the Flows checkout, with the overlay and the pull request's code installed, a throwaway script (not committed) prints, for the routes in spec FR-009, the `resolve` triple and the `reverse` path; for FR-010, each installed `weni.*` app's config class path and label; for FR-011, the `data` dict captured from `celery.execute.send_task` for every zone and window. Those strings are pasted into the tests as literals. The script is deleted and does not appear in the diff. The pull request description records the base commit and the versions of Django, `pytz`, `django-timezone-field`, and the Flows SHA.
- **Rationale**: FR-013 forbids computing the expected value in the test. Capturing once, by running the current code, is the same rule Flows 025 used.
- **Alternatives considered**: Computing the expected UTC offset in the test with `pytz`. Rejected: the test would keep passing after a behavior change, which is the failure the parity tests exist to catch. Importing `pytz` is also forbidden (FR-011).

## Elasticsearch, Node, and Mailroom

- **Decision**: The `tests` job does not start Elasticsearch, Node, or Mailroom.
- **Rationale**: Spec FR-002 excludes them. A `weni` test that needs one fails, and the D-5 capture records the reason "environment" with the missing service named. Adding the service would be a follow-up that changes this plan, not a silent addition during implementation.
- **Alternatives considered**: Copying the whole Flows CI service list. Rejected: most of it exists for `temba.*` tests this job does not run, and it makes the job slower and easier to break for reasons outside `weni`.
