"""Settings overlay: Flows CI settings, every production weni app, warning escalation.

Imported as DJANGO_SETTINGS_MODULE before django.setup(), so the warning filters
are in place while models and urls are imported.
"""

import ast
import warnings
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured

# The overlay exists to inherit the host CI settings unchanged. F405 is already
# ignored project-wide; F403 is the matching warning for the star import itself.
from temba.settings_ci import *  # noqa: F403

from weni_ci.deprecations import KNOWN_DEPRECATIONS

CI_PLACEHOLDER = "weni-ci-placeholder"
CI_UNUSED_ORIGIN = "https://weni-ci.invalid"

_WENI_PREREQUISITES = ("django_grpc_framework", "mozilla_django_oidc")
_ESCALATED_CATEGORIES = ("RemovedInDjango40Warning", "RemovedInDjango41Warning")


def _production_weni_apps():
    """Return the weni.* apps of temba/settings.py.prod, in production order.

    The file is parsed, not executed: importing it requires production secrets
    and mutates dicts shared with settings_common. If nodes are ignored, so the
    DISABLE_OIDC branch is not applied.
    """
    import temba

    prod_path = Path(temba.__file__).resolve().parent / "settings.py.prod"
    try:
        tree = ast.parse(prod_path.read_text())
    except (OSError, SyntaxError) as exc:
        raise ImproperlyConfigured("cannot parse %s: %s" % (prod_path, exc)) from exc

    found = []
    for node in tree.body:
        target = getattr(node, "target", None)
        value = getattr(node, "value", None)
        if not isinstance(node, ast.AugAssign) or not isinstance(target, ast.Name):
            continue
        if target.id != "INSTALLED_APPS" or not isinstance(value, ast.Tuple):
            continue
        for element in value.elts:
            name = element.value if isinstance(element, ast.Constant) else None
            if isinstance(name, str) and name.startswith("weni."):
                found.append(name)
    if not found:
        raise ImproperlyConfigured("temba/settings.py.prod declares no weni.* apps")
    return found


def _without_weni(installed):
    return tuple(app for app in installed if not (isinstance(app, str) and app.startswith("weni.")))


def _deprecation_category(name):
    from django.utils import deprecation

    return getattr(deprecation, name, None)


_installed = list(_without_weni(INSTALLED_APPS))  # noqa: F405
for _prerequisite in _WENI_PREREQUISITES:
    if _prerequisite not in _installed:
        _installed.append(_prerequisite)
_installed.extend(_production_weni_apps())
INSTALLED_APPS = tuple(_installed)  # noqa: F405

INFINITY_PLAN = "infinity"
ROUTER_PHONE_NUMBER_ID = "0"
DISABLED_CHANNELS_INTEGRATIONS = ()
CONNECT_BASE_URL = CI_UNUSED_ORIGIN
COURIER_S3_ENDPOINT = CI_UNUSED_ORIGIN
FIXED_SUPER_ACCESS_TOKEN = CI_PLACEHOLDER
SECRET_KEY_CHECK_LEGACY_USER = CI_PLACEHOLDER
OIDC_RP_CLIENT_ID = CI_PLACEHOLDER
OIDC_RP_CLIENT_SECRET = CI_PLACEHOLDER
OIDC_OP_TOKEN_ENDPOINT = CI_UNUSED_ORIGIN + "/token"
OIDC_OP_USER_ENDPOINT = CI_UNUSED_ORIGIN + "/user"
GRPC_FRAMEWORK = {"ROOT_HANDLERS_HOOK": "weni.grpc.core.urls.grpc_handlers"}
AUTHENTICATION_BACKENDS = AUTHENTICATION_BACKENDS + ("weni.auth.backends.WeniOIDCAuthenticationBackend",)  # noqa: F405
OIDC_DRF_AUTH_BACKEND = "weni.auth.backends.WeniOIDCAuthenticationBackend"

# Escalation first, baseline second. filterwarnings inserts at the front, so
# the baseline entries win for the warnings they match and still get printed.
for _category_name in _ESCALATED_CATEGORIES:
    _category = _deprecation_category(_category_name)
    if _category is not None:
        warnings.filterwarnings("error", category=_category, module=r"^weni\.")

_category_41 = _deprecation_category("RemovedInDjango41Warning")
if _category_41 is not None:
    warnings.filterwarnings("error", category=_category_41, message=r"^'weni\.")

for _entry in KNOWN_DEPRECATIONS:
    _category = _deprecation_category(_entry["category"])
    if _category is None:
        continue
    _filter = {"action": "default", "category": _category}
    if "module" in _entry:
        _filter["module"] = _entry["module"]
    if "message" in _entry:
        _filter["message"] = _entry["message"]
    warnings.filterwarnings(**_filter)

TEST_RUNNER = "weni_ci.runner.WeniTestRunner"
