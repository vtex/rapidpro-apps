# Contract: URL patterns that stay on `re_path`

**Date**: 2026-12-15
**Spec**: [../spec.md](../spec.md)

Public surface: the routes these five modules append from `AppConfig.ready()`. Paths, names, kwargs and suffix forms are unchanged. SemVer impact of the package release that contains the change: patch.

## Replacement rule

`django.conf.urls.url` is removed. Each call becomes `django.urls.re_path` with the same regex argument, the same view and the same name. No call becomes `path()`. No converter is added. `format_suffix_patterns(..., allowed=["json", "api"])` stays where it already is.

`weni/auth/urls.py` imports `include` from `django.urls`, in the same statement as `path` and `re_path`.

## Regexes that must remain

| Module | Regex | Name | Suffix wrapper |
|--------|-------|------|----------------|
| `weni/auth/urls.py` | `r"^oidc/"` | the include's own names (`oidc_authentication_callback`, `oidc_authentication_init`, `oidc_logout`) | no |
| `weni/s3/urls.py` | `r"^file/(?P<path>[\w\-./]+)$"` | `file_callback` | no |
| `weni/ticketer_queues/urls.py` | `r"ticketer_queues$"` | `api.v2.ticketer_queues` | yes |
| `weni/channel_stats/urls.py` | `r"^channel_stats$"` | `api.v2.channel_stats.channels` | yes |
| `weni/analytics_api/urls.py` | `r"^analytics/contacts/$"` | `api.v2.analytics.contacts` | yes |

The four `path()` routes in `weni/auth/urls.py` (`check-user-legacy`, `weni-authenticate`, `weni-flow-editor`, `weni-org-home`) are not part of the replacement. Their converters stay.

## Proof

`weni/utils/tests.py` `UrlRoutesParityTest` resolves and reverses the captured literals, including `.json` and `.api`, the `s3` suffix captured inside the `path` kwarg, and the 404 for `/api/v2/prefix-ticketer_queues`. That file is not modified. A diff of it against the merge-base is empty.

`rg -n "django\.conf\.urls import .*\burl\b" weni` prints nothing.
