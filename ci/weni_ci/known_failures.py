"""Failures present on three suite runs against Flows main.

Captured on 2026-12-15 with Django 3.2.25. Each entry failed the same
way on all three runs. The dict only shrinks from here: the change that
fixes a test removes its entry. follow_up points at this spec because it
is the decision that records these failures and leaves the fix to a later
spec.
"""

FOLLOW_UP = "specs/001-upgrade-protection-tests"


def _entry(outcome, reason):
    return {"outcome": outcome, "reason": reason, "follow_up": FOLLOW_UP}


KNOWN_FAILURES = {
    "weni.analytics_api.tests.AnalyticsFlowRunTest.test_by_status": _entry(
        "ERROR",
        "environment: the tests job does not start Mailroom, and the test calls localhost:8090.",
    ),
    "weni.analytics_api.tests.AnalyticsFlowRunTest.test_filter_after_and_before": _entry(
        "ERROR",
        "environment: the tests job does not start Mailroom, and the test calls localhost:8090.",
    ),
    "weni.analytics_api.tests.AnalyticsFlowRunTest.test_filter_by_flow_uuid": _entry(
        "ERROR",
        "environment: the tests job does not start Mailroom, and the test calls localhost:8090.",
    ),
    "weni.analytics_api.tests.AnalyticsFlowRunTest.test_flow_name_as_key": _entry(
        "ERROR",
        "environment: the tests job does not start Mailroom, and the test calls localhost:8090.",
    ),
    "weni.analytics_api.tests.AnalyticsFlowRunTest.test_has_stats": _entry(
        "ERROR",
        "environment: the tests job does not start Mailroom, and the test calls localhost:8090.",
    ),
    "weni.analytics_api.tests.AnalyticsFlowRunTest.test_return_is_a_dict": _entry(
        "ERROR",
        "environment: the tests job does not start Mailroom, and the test calls localhost:8090.",
    ),
    "weni.analytics_api.tests.AnalyticsFlowRunTest.test_stats_is_a_dict": _entry(
        "ERROR",
        "environment: the tests job does not start Mailroom, and the test calls localhost:8090.",
    ),
    "weni.analytics_api.tests.AnalyticsFlowRunTest.test_total": _entry(
        "ERROR",
        "environment: the tests job does not start Mailroom, and the test calls localhost:8090.",
    ),
    "weni.analytics_api.tests.AnalyticsFlowRunTest.test_uuid_is_returned": _entry(
        "ERROR",
        "environment: the tests job does not start Mailroom, and the test calls localhost:8090.",
    ),
    "weni.analytics_api.tests.AnalyticsContactTest.test_after_and_before": _entry(
        "ERROR",
        "environment: the analytics page template components-head.html is not built, and the tests job does not compile frontend assets.",
    ),
    "weni.analytics_api.tests.AnalyticsContactTest.test_by_date": _entry(
        "ERROR",
        "environment: the analytics page template components-head.html is not built, and the tests job does not compile frontend assets.",
    ),
    "weni.analytics_api.tests.AnalyticsContactTest.test_contacts_by_status": _entry(
        "ERROR",
        "environment: the analytics page template components-head.html is not built, and the tests job does not compile frontend assets.",
    ),
    "weni.analytics_api.tests.AnalyticsContactTest.test_deleted_contacts": _entry(
        "ERROR",
        "environment: the analytics page template components-head.html is not built, and the tests job does not compile frontend assets.",
    ),
    "weni.analytics_api.tests.AnalyticsContactTest.test_group_filter": _entry(
        "ERROR",
        "environment: the analytics page template components-head.html is not built, and the tests job does not compile frontend assets.",
    ),
    "weni.analytics_api.tests.AnalyticsContactTest.test_non_existent_group_filter": _entry(
        "ERROR",
        "environment: the analytics page template components-head.html is not built, and the tests job does not compile frontend assets.",
    ),
    "weni.analytics_api.tests.AnalyticsContactTest.test_total_contacts": _entry(
        "ERROR",
        "environment: the analytics page template components-head.html is not built, and the tests job does not compile frontend assets.",
    ),
    "weni.internal.channel.tests.CreateWACServiceTest.test_create_whatsapp_cloud_channel": _entry(
        "ERROR",
        "environment: the tests job does not start RabbitMQ, and channel release uses a connection that is not open.",
    ),
    "weni.internal.channel.tests.CreateWACServiceTest.test_create_whatsapp_cloud_channel_invalid_address": _entry(
        "ERROR",
        "environment: the tests job does not start RabbitMQ, and channel release uses a connection that is not open.",
    ),
    "weni.internal.channel.tests.ReleaseChannelTestCase.test_released_channel_is_active_equal_to_false": _entry(
        "ERROR",
        "environment: the tests job does not start RabbitMQ, and channel release uses a connection that is not open.",
    ),
    "unittest.loader._FailedTest.tests": _entry(
        "ERROR",
        "environment: weni.grpc.billing.tests imports weni.protobuf, and this repository does not ship those generated modules.",
    ),
    "weni.internal.channel.tests.CreateChannelTestCase.test_create_weni_web_chat_channel": _entry(
        "ERROR",
        "code-defect: the create response does not persist a Channel with the returned uuid.",
    ),
    "weni.internal.channel.tests.ListChannelTestCase.test_list_all_channels": _entry(
        "FAIL",
        "code-defect: the listed channel count is 9 and the test expects 7.",
    ),
    "weni.internal.classifier.tests.ClassifierCreateTestCase.test_create_classifier": _entry(
        "FAIL",
        "code-defect: the created classifier name is empty and the test expects 'Test Name'.",
    ),
    "weni.internal.classifier.tests.ClassifierDestroyTestCase.test_destroy_classifier_by_valid_uuid": _entry(
        "FAIL",
        "code-defect: destroying the classifier leaves it in the database.",
    ),
    "weni.internal.classifier.tests.ClassifierRetrieveTestCase.test_retrieve_classifier_by_valid_uuid": _entry(
        "FAIL",
        "code-defect: the retrieved classifier type is 'luis' and the test expects None.",
    ),
    "weni.internal.classifier.tests.ClassifierTestCase.test_list_classifier": _entry(
        "ERROR",
        "code-defect: listing classifiers raises KeyError on index 0.",
    ),
    "weni.internal.flows.tests.ListFlowTestCase.test_list_flow": _entry(
        "ERROR",
        "code-defect: listing flows reads .get on a string payload.",
    ),
    "weni.internal.orgs.tests.OrgCreateTest.test_create_org": _entry(
        "ERROR",
        "code-defect: creating an org inserts internal_project with a null project_uuid.",
    ),
    "weni.internal.orgs.tests.OrgDestroyTest.test_destroy_org": _entry(
        "FAIL",
        "code-defect: destroying the org leaves it active.",
    ),
    "weni.internal.orgs.tests.OrgListTest.test_list_orgs": _entry(
        "FAIL",
        "code-defect: the org list is empty and the test expects one org.",
    ),
    "weni.internal.statistic.tests.StatisticTestCase.test_retrieve": _entry(
        "ERROR",
        "code-defect: the statistic route is commented out in weni/internal/urls.py, so statistic-detail does not resolve.",
    ),
    "weni.internal.tickets.tests.test_views.UpdateTicketerQueueViewTestCase.test_create_queue_with_purpose": _entry(
        "ERROR",
        "code-defect: the queue update leaves the test transaction aborted.",
    ),
    "weni.internal.users.tests.UserPermissionRetrieveTestCase.test_user_permission_retrieve": _entry(
        "FAIL",
        "code-defect: retrieving the user permission returns no permission.",
    ),
    "weni.internal.users.tests.UserPermissionUpdateDestroyTestCase.test_user_permission_destroy": _entry(
        "FAIL",
        "code-defect: updating or destroying a user permission returns 404 and the test expects 400.",
    ),
    "weni.internal.users.tests.UserPermissionUpdateDestroyTestCase.test_user_permission_update": _entry(
        "FAIL",
        "code-defect: updating or destroying a user permission returns 404 and the test expects 400.",
    ),
    "weni.orgs_api.tests.FlagOrgTest.test_flag_org": _entry(
        "ERROR",
        "code-defect: the installed urls do not register org-suspend-flag.",
    ),
    "weni.orgs_api.tests.FlagOrgTest.test_flag_org_invalid_data": _entry(
        "ERROR",
        "code-defect: the installed urls do not register org-suspend-flag.",
    ),
    "weni.orgs_api.tests.SuspendOrgTest.test_block_org_without_config": _entry(
        "ERROR",
        "code-defect: the installed urls do not register org-is-suspended.",
    ),
    "weni.template_message.tests.CreateTemplateMessageTest.test_admin_create_template": _entry(
        "ERROR",
        "code-defect: TemplateTranslation.get_or_create requires category, and the test does not pass it.",
    ),
    "weni.template_message.tests.CreateTemplateMessageTest.test_create_template_without_country": _entry(
        "ERROR",
        "code-defect: TemplateTranslation.get_or_create requires category, and the test does not pass it.",
    ),
    "weni.template_message.tests.CreateTemplateMessageTest.test_editor_create_template": _entry(
        "ERROR",
        "code-defect: TemplateTranslation.get_or_create requires category, and the test does not pass it.",
    ),
}
