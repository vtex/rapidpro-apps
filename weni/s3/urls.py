from django.urls import re_path

from .views import WeniFileCallbackView


urlpatterns = [
    re_path(
        r"^file/(?P<path>[\w\-./]+)$",
        WeniFileCallbackView.as_view(),
        name="file_callback",
    ),
]
