"""Route and app-config literals captured from the current code. Do not recompute them."""

from django.test import SimpleTestCase
from django.urls import Resolver404, resolve, reverse

_PROJECT = "11111111-1111-1111-1111-111111111111"
_FLOW = "22222222-2222-2222-2222-222222222222"

# path, view, url_name, kwargs. None means resolve raises Resolver404.
_RESOLVE = (
    (
        "/api/v2/analytics/contacts/",
        "weni.analytics_api.views.ContactAnalyticsEndpoint",
        "api.v2.analytics.contacts",
        {},
    ),
    (
        "/api/v2/analytics/contacts.json",
        "weni.analytics_api.views.ContactAnalyticsEndpoint",
        "api.v2.analytics.contacts",
        {"format": "json"},
    ),
    (
        "/api/v2/analytics/contacts.api",
        "weni.analytics_api.views.ContactAnalyticsEndpoint",
        "api.v2.analytics.contacts",
        {"format": "api"},
    ),
    (
        "/api/v2/channel_stats",
        "weni.channel_stats.views.ChannelStatsEndpoint",
        "api.v2.channel_stats.channels",
        {},
    ),
    (
        "/api/v2/channel_stats.json",
        "weni.channel_stats.views.ChannelStatsEndpoint",
        "api.v2.channel_stats.channels",
        {"format": "json"},
    ),
    (
        "/api/v2/channel_stats.api",
        "weni.channel_stats.views.ChannelStatsEndpoint",
        "api.v2.channel_stats.channels",
        {"format": "api"},
    ),
    (
        "/api/v2/ticketer_queues",
        "weni.ticketer_queues.views.TicketerQueuesEndpoint",
        "api.v2.ticketer_queues",
        {},
    ),
    (
        "/api/v2/ticketer_queues.json",
        "weni.ticketer_queues.views.TicketerQueuesEndpoint",
        "api.v2.ticketer_queues",
        {"format": "json"},
    ),
    (
        "/api/v2/ticketer_queues.api",
        "weni.ticketer_queues.views.TicketerQueuesEndpoint",
        "api.v2.ticketer_queues",
        {"format": "api"},
    ),
    # Django resolves with re.match, which anchors at the start, so the missing
    # "^" on r"ticketer_queues$" does not admit a prefix. 404 is today's behavior.
    ("/api/v2/prefix-ticketer_queues", None, None, None),
    (
        "/api/v2/file/reports/2026",
        "weni.s3.views.WeniFileCallbackView",
        "file_callback",
        {"path": "reports/2026"},
    ),
    (
        "/api/v2/file/reports/2026.json",
        "weni.s3.views.WeniFileCallbackView",
        "file_callback",
        {"path": "reports/2026.json"},
    ),
    (
        "/api/v2/file/reports/2026.api",
        "weni.s3.views.WeniFileCallbackView",
        "file_callback",
        {"path": "reports/2026.api"},
    ),
    (
        "/oidc/callback/",
        "mozilla_django_oidc.views.OIDCAuthenticationCallbackView",
        "oidc_authentication_callback",
        {},
    ),
    (
        "/oidc/authenticate/",
        "mozilla_django_oidc.views.OIDCAuthenticationRequestView",
        "oidc_authentication_init",
        {},
    ),
    ("/oidc/logout/", "mozilla_django_oidc.views.OIDCLogoutView", "oidc_logout", {}),
    (
        "/check-user-legacy/a@b.c/",
        "weni.auth.views.check_user_legacy",
        "check-user-legacy",
        {"email": "a@b.c"},
    ),
    (
        "/weni/%s/authenticate" % _PROJECT,
        "weni.auth.views.WeniAuthenticationRequestView",
        "weni-authenticate",
        {"project": _PROJECT},
    ),
    (
        "/weni/%s/flow/%s/editor" % (_PROJECT, _FLOW),
        "weni.auth.views.FlowEditorRedirectView",
        "weni-flow-editor",
        {"project": _PROJECT, "uuid": _FLOW},
    ),
    (
        "/weni/%s/config" % _PROJECT,
        "weni.auth.views.OrgHomeRedirectView",
        "weni-org-home",
        {"project": _PROJECT},
    ),
)

_REVERSE = (
    ("api.v2.analytics.contacts", {}, "/api/v2/analytics/contacts/"),
    ("api.v2.analytics.contacts", {"format": "json"}, "/api/v2/analytics/contacts.json"),
    ("api.v2.analytics.contacts", {"format": "api"}, "/api/v2/analytics/contacts.api"),
    ("api.v2.channel_stats.channels", {}, "/api/v2/channel_stats"),
    ("api.v2.channel_stats.channels", {"format": "json"}, "/api/v2/channel_stats.json"),
    ("api.v2.channel_stats.channels", {"format": "api"}, "/api/v2/channel_stats.api"),
    ("api.v2.ticketer_queues", {}, "/api/v2/ticketer_queues"),
    ("api.v2.ticketer_queues", {"format": "json"}, "/api/v2/ticketer_queues.json"),
    ("api.v2.ticketer_queues", {"format": "api"}, "/api/v2/ticketer_queues.api"),
    ("file_callback", {"path": "reports/2026"}, "/api/v2/file/reports/2026"),
    ("oidc_authentication_callback", {}, "/oidc/callback/"),
    ("oidc_authentication_init", {}, "/oidc/authenticate/"),
    ("oidc_logout", {}, "/oidc/logout/"),
    ("check-user-legacy", {"email": "a@b.c"}, "/check-user-legacy/a@b.c/"),
    ("weni-authenticate", {"project": _PROJECT}, "/weni/%s/authenticate" % _PROJECT),
    (
        "weni-flow-editor",
        {"project": _PROJECT, "uuid": _FLOW},
        "/weni/%s/flow/%s/editor" % (_PROJECT, _FLOW),
    ),
    ("weni-org-home", {"project": _PROJECT}, "/weni/%s/config" % _PROJECT),
)

# name -> (dotted AppConfig, label), captured from the populated app registry.
_APPS = {
    "weni.activities": ("weni.activities.apps.ActivitiesConfig", "activities"),
    "weni.analytics_api": ("weni.analytics_api.apps.AnalyticsApiConfig", "analytics_api"),
    "weni.auth": ("weni.auth.apps.AuthConfig", "weni_auth"),
    "weni.channel_stats": ("weni.channel_stats.apps.ChannelStatsConfig", "channel_stats"),
    "weni.grpc.billing": ("weni.grpc.billing.apps.BillingAppConfig", "billing"),
    "weni.grpc.core": ("weni.grpc.core.apps.GrpcCentralConfig", "core"),
    "weni.grpc.flow": ("weni.grpc.flow.apps.FlowGrpcConfig", "flow"),
    "weni.grpc.org": ("weni.grpc.org.apps.OrgGrpcConfig", "org"),
    "weni.grpc.statistic": ("weni.grpc.statistic.apps.StatisticGrpcConfig", "statistic"),
    "weni.grpc.user": ("weni.grpc.user.apps.UserGrpcConfig", "user"),
    "weni.internal": ("weni.internal.apps.InternalConfig", "internal"),
    "weni.orgs_api": ("weni.orgs_api.apps.OrgApiConfig", "orgs_api"),
    "weni.s3": ("weni.s3.apps.S3Config", "s3"),
    "weni.success_orgs": ("weni.success_orgs.apps.SucessOrgsConfig", "success_orgs"),
    "weni.template_message": ("weni.template_message.apps.TemplateMessageConfig", "template_message"),
    "weni.ticketer_queues": ("weni.ticketer_queues.apps.TicketerQueuesConfig", "ticketer_queues"),
}


def _view_path(match):
    func = match.func
    view = getattr(func, "view_class", None) or getattr(func, "cls", None) or func
    return view.__module__ + "." + view.__name__


def _string_kwargs(match):
    return {key: value if isinstance(value, str) else str(value) for key, value in match.kwargs.items()}


class UrlRoutesParityTest(SimpleTestCase):
    def test_resolve_matches_captured_literals(self):
        for path, view, url_name, kwargs in _RESOLVE:
            with self.subTest(path=path):
                if view is None:
                    with self.assertRaises(Resolver404):
                        resolve(path)
                    continue
                match = resolve(path)
                self.assertEqual(_view_path(match), view)
                self.assertEqual(match.url_name, url_name)
                self.assertEqual(_string_kwargs(match), kwargs)

    def test_reverse_matches_captured_literals(self):
        for name, kwargs, path in _REVERSE:
            with self.subTest(name=name, kwargs=kwargs):
                self.assertEqual(reverse(name, kwargs=kwargs), path)


class AppConfigParityTest(SimpleTestCase):
    def test_installed_weni_apps_match_captured_literals(self):
        from django.apps import apps

        installed = {config.name: config for config in apps.get_app_configs() if config.name.startswith("weni.")}
        self.assertEqual(set(installed), set(_APPS))
        for name, (class_path, label) in _APPS.items():
            with self.subTest(app=name):
                config = installed[name]
                cls = config.__class__
                self.assertEqual(cls.__module__ + "." + cls.__name__, class_path)
                self.assertEqual(config.label, label)
