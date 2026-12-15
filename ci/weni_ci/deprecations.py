"""Deprecation warnings the current code already emits.

The ``url()`` and ``default_app_config`` emitters were removed by
``specs/002-django-removed-apis``. The tuple stays empty on purpose:
a new emitter is not added here; it fails the run.
"""

KNOWN_DEPRECATIONS = ()
