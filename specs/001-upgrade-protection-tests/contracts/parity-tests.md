# Contract: parity tests

**Date**: 2026-12-15
**Spec**: [../spec.md](../spec.md) FR-009, FR-010, FR-011, FR-013

Later specs may replace `url()`, remove `default_app_config`, and switch `pytz` for `zoneinfo`. They must not change the literals these tests hold. A literal changes only when the captured behavior itself changes, and that change is the subject of its own spec.

The literals are captured by the procedure in [../research.md](../research.md) ("Literal capture"). This contract says what is captured and what each test compares. It does not list the captured strings: those exist only as literals in the tests, so they cannot drift from a second copy here.

## `weni.utils.tests.UrlRoutesParityTest`

For every route in `weni/analytics_api/urls.py`, `weni/ticketer_queues/urls.py`, `weni/s3/urls.py`, `weni/channel_stats/urls.py`, and `weni/auth/urls.py` (the three names from `mozilla_django_oidc.urls` under `oidc/`, and the four `path()` routes):

| Asserted value | Source |
|----------------|--------|
| Dotted view path | `resolve(path)`, from `func.view_class`, else `func.cls`, else the function |
| `url_name` and `kwargs` | `resolve(path)` |
| Reversed path | `reverse(name, kwargs=...)` |

The three `format_suffix_patterns` modules are asserted bare, with `.json`, and with `.api`, and reversed with `format`. `s3` and `auth` are asserted at the `.json` and `.api` paths too, recording whatever they resolve to today. `ticketer_queues` includes one path that matches only because `r"ticketer_queues$"` has no leading anchor.

Compared types are strings and dicts. No response body is compared.

## `weni.utils.tests.AppConfigParityTest`

| Asserted value | Source |
|----------------|--------|
| Set of installed app names starting with `weni.` | `django.apps.apps.get_app_configs()` |
| Dotted `AppConfig` class path and `label`, per installed `weni` app | `apps.get_app_config(label)` |

The set is the production list the overlay read, so this test also fails when the overlay installs a different set than the one captured.

## `weni.internal.msgs.tests.tests.TemplateMessagesTimezoneParityTest`

Enters through `GET` of the reversed `template-messages-list` URL with `project_uuid`, `start_date`, `end_date` (`%m-%d-%Y`), and `user`. `celery.execute.send_task` is patched. The timezone is written to `Org.timezone` by name and reloaded from the database.

| Asserted value | Source |
|----------------|--------|
| `data["start_date"]`, `data["end_date"]`, `data["title"]` | kwargs of the patched `send_task` call |

Zones: `UTC`, `Africa/Kigali`, `America/New_York`, `Europe/Dublin`, `America/Sao_Paulo`.

Windows: one day on `2026-03-08`, `2026-11-01`, `2026-03-29`, `2026-10-25`, `2018-11-04`, `2026-01-15`, `2026-07-15`, and `2018-02-17`; plus `2026-03-01` through `2026-03-31`. Also the empty-timezone fallback, set with a queryset `update`.

The test does not import `pytz` or `zoneinfo` and does not compare timezone objects. Each zone and window is a `subTest`.

The same class asserts two non-parity outcomes, which are behavior rather than captured literals: a user without `can_communicate_internally` gets 403 and no task is sent; an unknown user gets 403 with the current response body and no task is sent.

## What a later spec owes this contract

- Replacing `url()` with `re_path` keeps every resolved and reversed string. The `.json` and `.api` rows stay.
- Removing `default_app_config` keeps every class path and label. The app-name set stays.
- Replacing `pytz` keeps every `start_date`, `end_date`, and `title`. If one must change, that spec says so and updates the literal in the same pull request. This contract is then amended.
