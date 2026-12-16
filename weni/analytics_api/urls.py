from django.urls import re_path
from rest_framework.urlpatterns import format_suffix_patterns

from .views import ContactAnalyticsEndpoint

urlpatterns = [
    re_path(
        r"^analytics/contacts/$",
        ContactAnalyticsEndpoint.as_view(),
        name="api.v2.analytics.contacts",
    ),
]

urlpatterns = format_suffix_patterns(urlpatterns, allowed=["json", "api"])
