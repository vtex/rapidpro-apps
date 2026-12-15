# Data Model: Replace Django 4.0 and 4.1 APIs removed from weni-rp-apps

**Date**: 2026-12-15
**Spec**: [spec.md](spec.md)

No database table, column, migration or cache key changes. The previous `weni-rp-apps` release keeps working against the same schema. Rollback does not run a migration.

## `KNOWN_DEPRECATIONS`

Source constant in `ci/weni_ci/deprecations.py`. Not shipped in the wheel (`pyproject.toml` packages only `weni`).

| | Before this change | After this change |
|--|--------------------|-------------------|
| Shape | tuple of dicts, one per emitter | empty tuple `()` |
| `RemovedInDjango40Warning` rows | 5, keyed by `module` regex of a `weni.*.urls` module | none |
| `RemovedInDjango41Warning` rows | 12, keyed by `message` regex of an installed app's `default_app_config` warning | none |
| Who may add a row | nobody (spec 001) | nobody |

The two helpers `_URL_MODULES` and `_DEFAULT_APP_CONFIGS` are removed with the rows. `ci/weni_ci/settings.py` still loops the tuple and still installs the two error filters. An empty tuple adds no `default` exemption.

`weni.grpc.channel` and `weni.grpc.classifier` never had a row. They are not installed, so they never emitted during `django.setup()`.

## App identity

Not a stored record. The populated app registry, which `AppConfigParityTest` reads, must stay as captured in `weni/utils/tests.py` `_APPS`. This change does not add, remove or rename an installed app. Each of the fourteen packages keeps the single `AppConfig` subclass already in its `apps.py`:

| Package | Class the attribute names today | Installed |
|---------|----------------------------------|-----------|
| `weni.orgs_api` | `weni.orgs_api.apps.OrgApiConfig` | yes |
| `weni.channel_stats` | `weni.channel_stats.apps.ChannelStatsConfig` | yes |
| `weni.auth` | `weni.auth.apps.AuthConfig` (`label = "weni_auth"`) | yes |
| `weni.template_message` | `weni.template_message.apps.TemplateMessageConfig` | yes |
| `weni.analytics_api` | `weni.analytics_api.apps.AnalyticsApiConfig` | yes |
| `weni.ticketer_queues` | `weni.ticketer_queues.apps.TicketerQueuesConfig` | yes |
| `weni.s3` | `weni.s3.apps.S3Config` | yes |
| `weni.grpc.core` | `weni.grpc.core.apps.GrpcCentralConfig` | yes |
| `weni.grpc.org` | `weni.grpc.org.apps.OrgGrpcConfig` | yes |
| `weni.grpc.user` | `weni.grpc.user.apps.UserGrpcConfig` | yes |
| `weni.grpc.flow` | `weni.grpc.flow.apps.FlowGrpcConfig` | yes |
| `weni.grpc.statistic` | `weni.grpc.statistic.apps.StatisticGrpcConfig` | yes |
| `weni.grpc.channel` | `weni.grpc.channel.apps.ChannelGrpcConfig` | no |
| `weni.grpc.classifier` | `weni.grpc.classifier.apps.ClassifierGrpcConfig` | no |

No state transition. The attribute is removed; discovery selects the same class.

## Routes

Not stored. The regex strings that must survive are in [contracts/url-patterns.md](contracts/url-patterns.md). The resolved and reversed strings that prove them are the literals already in `weni/utils/tests.py`. They are not copied here and they are not edited.
