"""Deprecation warnings the current code already emits.

Each entry has ``category``, exactly one of ``module`` or ``message``, and
``reason``. A matching warning is printed and does not fail the run. The list
only shrinks: the spec that replaces the API removes the entry. A new emitter
is not added here; it fails the run.
"""

# RemovedInDjango41Warning for default_app_config. Django attributes it to
# django.apps.registry; only the message names the app.
_DEFAULT_APP_CONFIGS = (
    "weni.orgs_api",
    "weni.channel_stats",
    "weni.auth",
    "weni.template_message",
    "weni.analytics_api",
    "weni.ticketer_queues",
    "weni.s3",
    "weni.grpc.core",
    "weni.grpc.org",
    "weni.grpc.user",
    "weni.grpc.flow",
    "weni.grpc.statistic",
)

KNOWN_DEPRECATIONS = tuple(
    {
        "category": "RemovedInDjango41Warning",
        "message": r"^'%s' defines default_app_config" % app.replace(".", r"\."),
        "reason": ("%s defines default_app_config. A later spec removes it and removes " "this entry." % app),
    }
    for app in _DEFAULT_APP_CONFIGS
)
