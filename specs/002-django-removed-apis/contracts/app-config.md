# Contract: app configuration after `default_app_config` is removed

**Date**: 2026-12-15
**Spec**: [../spec.md](../spec.md)

Public surface: the `AppConfig` class and `label` of every installed `weni.*` app. Unchanged. SemVer impact: patch, backward compatible on Django >= 3.2.

## What changes

The assignment `default_app_config = "..."` is deleted from these fourteen modules. Each file remains, with length 0.

`weni/auth/__init__.py`, `weni/s3/__init__.py`, `weni/ticketer_queues/__init__.py`, `weni/channel_stats/__init__.py`, `weni/analytics_api/__init__.py`, `weni/orgs_api/__init__.py`, `weni/template_message/__init__.py`, `weni/grpc/core/__init__.py`, `weni/grpc/org/__init__.py`, `weni/grpc/user/__init__.py`, `weni/grpc/flow/__init__.py`, `weni/grpc/statistic/__init__.py`, `weni/grpc/channel/__init__.py`, `weni/grpc/classifier/__init__.py`.

No `apps.py` changes. No gRPC service, serializer, handler, proto or `weni/grpc/**/urls.py` changes. The class each attribute names today is the class Django 3.2 discovers. The list is in [../data-model.md](../data-model.md).

## What callers observe

Flows lists module paths in `INSTALLED_APPS` (`weni.s3`, not `weni.s3.apps.S3Config`). Startup still loads the same class and the same label. `weni.auth` stays `weni_auth`. The installed set does not gain `weni.grpc.channel` or `weni.grpc.classifier`.

## Proof

`weni.utils.tests.AppConfigParityTest` passes with `weni/utils/tests.py` unmodified. `rg -n "default_app_config" weni` prints nothing. `git diff -- weni/grpc` names only the seven `__init__.py` files.
