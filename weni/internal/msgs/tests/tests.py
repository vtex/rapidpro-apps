from unittest.mock import patch

from django.contrib.auth.models import Permission
from django.contrib.contenttypes.models import ContentType
from django.urls import reverse
from rest_framework.test import APIClient

from temba.tests import TembaTest
from weni.internal.models import Project

# Literals captured by running convert_dates_with_timezone on the current code.
# Django 3.2.25, pytz 2025.2, django-timezone-field 5.1. Do not recompute them.
CAPTURED_WINDOWS = (
    (
        "UTC",
        "03-08-2026",
        "03-08-2026",
        "2026-03-08 00:00:00",
        "2026-03-08 23:59:59",
        "Relatório de Mensagens Enviadas entre 08/03/2026 e 08/03/2026",
    ),
    (
        "UTC",
        "11-01-2026",
        "11-01-2026",
        "2026-11-01 00:00:00",
        "2026-11-01 23:59:59",
        "Relatório de Mensagens Enviadas entre 01/11/2026 e 01/11/2026",
    ),
    (
        "UTC",
        "03-29-2026",
        "03-29-2026",
        "2026-03-29 00:00:00",
        "2026-03-29 23:59:59",
        "Relatório de Mensagens Enviadas entre 29/03/2026 e 29/03/2026",
    ),
    (
        "UTC",
        "10-25-2026",
        "10-25-2026",
        "2026-10-25 00:00:00",
        "2026-10-25 23:59:59",
        "Relatório de Mensagens Enviadas entre 25/10/2026 e 25/10/2026",
    ),
    (
        "UTC",
        "11-04-2018",
        "11-04-2018",
        "2018-11-04 00:00:00",
        "2018-11-04 23:59:59",
        "Relatório de Mensagens Enviadas entre 04/11/2018 e 04/11/2018",
    ),
    (
        "UTC",
        "01-15-2026",
        "01-15-2026",
        "2026-01-15 00:00:00",
        "2026-01-15 23:59:59",
        "Relatório de Mensagens Enviadas entre 15/01/2026 e 15/01/2026",
    ),
    (
        "UTC",
        "07-15-2026",
        "07-15-2026",
        "2026-07-15 00:00:00",
        "2026-07-15 23:59:59",
        "Relatório de Mensagens Enviadas entre 15/07/2026 e 15/07/2026",
    ),
    (
        "UTC",
        "02-17-2018",
        "02-17-2018",
        "2018-02-17 00:00:00",
        "2018-02-17 23:59:59",
        "Relatório de Mensagens Enviadas entre 17/02/2018 e 17/02/2018",
    ),
    (
        "UTC",
        "03-01-2026",
        "03-31-2026",
        "2026-03-01 00:00:00",
        "2026-03-31 23:59:59",
        "Relatório de Mensagens Enviadas entre 01/03/2026 e 31/03/2026",
    ),
    (
        "Africa/Kigali",
        "03-08-2026",
        "03-08-2026",
        "2026-03-07 22:00:00",
        "2026-03-08 21:59:59",
        "Relatório de Mensagens Enviadas entre 08/03/2026 e 08/03/2026",
    ),
    (
        "Africa/Kigali",
        "11-01-2026",
        "11-01-2026",
        "2026-10-31 22:00:00",
        "2026-11-01 21:59:59",
        "Relatório de Mensagens Enviadas entre 01/11/2026 e 01/11/2026",
    ),
    (
        "Africa/Kigali",
        "03-29-2026",
        "03-29-2026",
        "2026-03-28 22:00:00",
        "2026-03-29 21:59:59",
        "Relatório de Mensagens Enviadas entre 29/03/2026 e 29/03/2026",
    ),
    (
        "Africa/Kigali",
        "10-25-2026",
        "10-25-2026",
        "2026-10-24 22:00:00",
        "2026-10-25 21:59:59",
        "Relatório de Mensagens Enviadas entre 25/10/2026 e 25/10/2026",
    ),
    (
        "Africa/Kigali",
        "11-04-2018",
        "11-04-2018",
        "2018-11-03 22:00:00",
        "2018-11-04 21:59:59",
        "Relatório de Mensagens Enviadas entre 04/11/2018 e 04/11/2018",
    ),
    (
        "Africa/Kigali",
        "01-15-2026",
        "01-15-2026",
        "2026-01-14 22:00:00",
        "2026-01-15 21:59:59",
        "Relatório de Mensagens Enviadas entre 15/01/2026 e 15/01/2026",
    ),
    (
        "Africa/Kigali",
        "07-15-2026",
        "07-15-2026",
        "2026-07-14 22:00:00",
        "2026-07-15 21:59:59",
        "Relatório de Mensagens Enviadas entre 15/07/2026 e 15/07/2026",
    ),
    (
        "Africa/Kigali",
        "02-17-2018",
        "02-17-2018",
        "2018-02-16 22:00:00",
        "2018-02-17 21:59:59",
        "Relatório de Mensagens Enviadas entre 17/02/2018 e 17/02/2018",
    ),
    (
        "Africa/Kigali",
        "03-01-2026",
        "03-31-2026",
        "2026-02-28 22:00:00",
        "2026-03-31 21:59:59",
        "Relatório de Mensagens Enviadas entre 01/03/2026 e 31/03/2026",
    ),
    (
        "America/New_York",
        "03-08-2026",
        "03-08-2026",
        "2026-03-08 05:00:00",
        "2026-03-09 03:59:59",
        "Relatório de Mensagens Enviadas entre 08/03/2026 e 08/03/2026",
    ),
    (
        "America/New_York",
        "11-01-2026",
        "11-01-2026",
        "2026-11-01 04:00:00",
        "2026-11-02 04:59:59",
        "Relatório de Mensagens Enviadas entre 01/11/2026 e 01/11/2026",
    ),
    (
        "America/New_York",
        "03-29-2026",
        "03-29-2026",
        "2026-03-29 04:00:00",
        "2026-03-30 03:59:59",
        "Relatório de Mensagens Enviadas entre 29/03/2026 e 29/03/2026",
    ),
    (
        "America/New_York",
        "10-25-2026",
        "10-25-2026",
        "2026-10-25 04:00:00",
        "2026-10-26 03:59:59",
        "Relatório de Mensagens Enviadas entre 25/10/2026 e 25/10/2026",
    ),
    (
        "America/New_York",
        "11-04-2018",
        "11-04-2018",
        "2018-11-04 04:00:00",
        "2018-11-05 04:59:59",
        "Relatório de Mensagens Enviadas entre 04/11/2018 e 04/11/2018",
    ),
    (
        "America/New_York",
        "01-15-2026",
        "01-15-2026",
        "2026-01-15 05:00:00",
        "2026-01-16 04:59:59",
        "Relatório de Mensagens Enviadas entre 15/01/2026 e 15/01/2026",
    ),
    (
        "America/New_York",
        "07-15-2026",
        "07-15-2026",
        "2026-07-15 04:00:00",
        "2026-07-16 03:59:59",
        "Relatório de Mensagens Enviadas entre 15/07/2026 e 15/07/2026",
    ),
    (
        "America/New_York",
        "02-17-2018",
        "02-17-2018",
        "2018-02-17 05:00:00",
        "2018-02-18 04:59:59",
        "Relatório de Mensagens Enviadas entre 17/02/2018 e 17/02/2018",
    ),
    (
        "America/New_York",
        "03-01-2026",
        "03-31-2026",
        "2026-03-01 05:00:00",
        "2026-04-01 03:59:59",
        "Relatório de Mensagens Enviadas entre 01/03/2026 e 31/03/2026",
    ),
    (
        "Europe/Dublin",
        "03-08-2026",
        "03-08-2026",
        "2026-03-08 00:00:00",
        "2026-03-08 23:59:59",
        "Relatório de Mensagens Enviadas entre 08/03/2026 e 08/03/2026",
    ),
    (
        "Europe/Dublin",
        "11-01-2026",
        "11-01-2026",
        "2026-11-01 00:00:00",
        "2026-11-01 23:59:59",
        "Relatório de Mensagens Enviadas entre 01/11/2026 e 01/11/2026",
    ),
    (
        "Europe/Dublin",
        "03-29-2026",
        "03-29-2026",
        "2026-03-29 00:00:00",
        "2026-03-29 22:59:59",
        "Relatório de Mensagens Enviadas entre 29/03/2026 e 29/03/2026",
    ),
    (
        "Europe/Dublin",
        "10-25-2026",
        "10-25-2026",
        "2026-10-24 23:00:00",
        "2026-10-25 23:59:59",
        "Relatório de Mensagens Enviadas entre 25/10/2026 e 25/10/2026",
    ),
    (
        "Europe/Dublin",
        "11-04-2018",
        "11-04-2018",
        "2018-11-04 00:00:00",
        "2018-11-04 23:59:59",
        "Relatório de Mensagens Enviadas entre 04/11/2018 e 04/11/2018",
    ),
    (
        "Europe/Dublin",
        "01-15-2026",
        "01-15-2026",
        "2026-01-15 00:00:00",
        "2026-01-15 23:59:59",
        "Relatório de Mensagens Enviadas entre 15/01/2026 e 15/01/2026",
    ),
    (
        "Europe/Dublin",
        "07-15-2026",
        "07-15-2026",
        "2026-07-14 23:00:00",
        "2026-07-15 22:59:59",
        "Relatório de Mensagens Enviadas entre 15/07/2026 e 15/07/2026",
    ),
    (
        "Europe/Dublin",
        "02-17-2018",
        "02-17-2018",
        "2018-02-17 00:00:00",
        "2018-02-17 23:59:59",
        "Relatório de Mensagens Enviadas entre 17/02/2018 e 17/02/2018",
    ),
    (
        "Europe/Dublin",
        "03-01-2026",
        "03-31-2026",
        "2026-03-01 00:00:00",
        "2026-03-31 22:59:59",
        "Relatório de Mensagens Enviadas entre 01/03/2026 e 31/03/2026",
    ),
    (
        "America/Sao_Paulo",
        "03-08-2026",
        "03-08-2026",
        "2026-03-08 03:00:00",
        "2026-03-09 02:59:59",
        "Relatório de Mensagens Enviadas entre 08/03/2026 e 08/03/2026",
    ),
    (
        "America/Sao_Paulo",
        "11-01-2026",
        "11-01-2026",
        "2026-11-01 03:00:00",
        "2026-11-02 02:59:59",
        "Relatório de Mensagens Enviadas entre 01/11/2026 e 01/11/2026",
    ),
    (
        "America/Sao_Paulo",
        "03-29-2026",
        "03-29-2026",
        "2026-03-29 03:00:00",
        "2026-03-30 02:59:59",
        "Relatório de Mensagens Enviadas entre 29/03/2026 e 29/03/2026",
    ),
    (
        "America/Sao_Paulo",
        "10-25-2026",
        "10-25-2026",
        "2026-10-25 03:00:00",
        "2026-10-26 02:59:59",
        "Relatório de Mensagens Enviadas entre 25/10/2026 e 25/10/2026",
    ),
    (
        "America/Sao_Paulo",
        "11-04-2018",
        "11-04-2018",
        "2018-11-04 03:00:00",
        "2018-11-05 01:59:59",
        "Relatório de Mensagens Enviadas entre 04/11/2018 e 04/11/2018",
    ),
    (
        "America/Sao_Paulo",
        "01-15-2026",
        "01-15-2026",
        "2026-01-15 03:00:00",
        "2026-01-16 02:59:59",
        "Relatório de Mensagens Enviadas entre 15/01/2026 e 15/01/2026",
    ),
    (
        "America/Sao_Paulo",
        "07-15-2026",
        "07-15-2026",
        "2026-07-15 03:00:00",
        "2026-07-16 02:59:59",
        "Relatório de Mensagens Enviadas entre 15/07/2026 e 15/07/2026",
    ),
    (
        "America/Sao_Paulo",
        "02-17-2018",
        "02-17-2018",
        "2018-02-17 02:00:00",
        "2018-02-18 02:59:59",
        "Relatório de Mensagens Enviadas entre 17/02/2018 e 17/02/2018",
    ),
    (
        "America/Sao_Paulo",
        "03-01-2026",
        "03-31-2026",
        "2026-03-01 03:00:00",
        "2026-04-01 02:59:59",
        "Relatório de Mensagens Enviadas entre 01/03/2026 e 31/03/2026",
    ),
)

UNKNOWN_USER_DETAIL = "Error generating report. User: missing@example.com, not found in flow"


class TemplateMessagesTimezoneParityTest(TembaTest):
    def setUp(self):
        super().setUp()
        content_type = ContentType.objects.get_for_model(self.user.__class__)
        permission, _ = Permission.objects.get_or_create(
            codename="can_communicate_internally",
            name="can communicate internally",
            content_type=content_type,
        )
        self.user.user_permissions.add(permission)
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

    def _set_timezone(self, zone_name):
        # Store the zone name directly. Assigning it on the model would need a
        # pytz object, and this test must not import pytz or zoneinfo.
        Project.objects.filter(pk=self.project.pk).update(timezone=zone_name)
        self.project.refresh_from_db()

    def _get(self, start_date, end_date, user_email):
        url = reverse("template-messages-list")
        return self.client.get(
            url,
            {
                "project_uuid": self.project.project_uuid,
                "start_date": start_date,
                "end_date": end_date,
                "user": user_email,
            },
        )

    @patch("celery.execute.send_task")
    def test_windows_match_captured_literals(self, send_task):
        for zone, start_date, end_date, utc_start, utc_end, title in CAPTURED_WINDOWS:
            with self.subTest(zone=zone, start_date=start_date, end_date=end_date):
                self._set_timezone(zone)
                send_task.reset_mock()
                response = self._get(start_date, end_date, self.user.email)
                self.assertEqual(response.status_code, 200)
                data = send_task.call_args.kwargs["kwargs"]["data"]
                self.assertEqual(data["start_date"], utc_start)
                self.assertEqual(data["end_date"], utc_end)
                self.assertEqual(data["title"], title)

    @patch("celery.execute.send_task")
    def test_empty_timezone_falls_back_to_utc(self, send_task):
        Project.objects.filter(pk=self.project.pk).update(timezone="")
        self.project.refresh_from_db()
        response = self._get("01-15-2026", "01-15-2026", self.user.email)
        self.assertEqual(response.status_code, 200)
        data = send_task.call_args.kwargs["kwargs"]["data"]
        self.assertEqual(data["start_date"], "2026-01-15 00:00:00")
        self.assertEqual(data["end_date"], "2026-01-15 23:59:59")
        self.assertEqual(data["title"], "Relatório de Mensagens Enviadas entre 15/01/2026 e 15/01/2026")

    @patch("celery.execute.send_task")
    def test_missing_permission_is_refused(self, send_task):
        self.client.force_authenticate(user=self.editor)
        response = self._get("01-15-2026", "01-15-2026", self.editor.email)
        self.assertEqual(response.status_code, 403)
        send_task.assert_not_called()

    @patch("celery.execute.send_task")
    def test_unknown_user_is_refused(self, send_task):
        response = self._get("01-15-2026", "01-15-2026", "missing@example.com")
        self.assertEqual(response.status_code, 403)
        self.assertEqual(response.data["detail"], UNKNOWN_USER_DETAIL)
        send_task.assert_not_called()
