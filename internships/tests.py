"""Lab 06: REST API tests (run with: python manage.py test)."""
import datetime

from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

from .models import InternshipRequest

User = get_user_model()
LIST_URL = '/api/v1/internships/'
PAYLOAD = {'company_name': 'Agoda', 'position': 'Backend Intern',
           'start_date': '2027-06-01', 'end_date': '2027-09-30'}


def detail_url(pk):
    return f'/api/v1/internships/{pk}/'


class InternshipAPITests(APITestCase):
    def setUp(self):
        self.student = User.objects.create_user('stu', 'stu@example.com', 'Str0ng-Pass!42')
        self.client.force_authenticate(self.student)

    def make_request(self, **extra):
        data = {'student': self.student, 'company_name': 'SCB', 'position': 'Dev Intern',
                'start_date': datetime.date(2027, 6, 1), 'end_date': datetime.date(2027, 9, 30)}
        data.update(extra)
        return InternshipRequest.objects.create(**data)

    def test_login_required(self):
        self.client.force_authenticate(None)
        self.assertEqual(self.client.get(LIST_URL).status_code, status.HTTP_403_FORBIDDEN)

    def test_list_empty_returns_200_and_array(self):
        r = self.client.get(LIST_URL)
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertEqual(r.json(), [])

    def test_create_returns_201_and_sets_student(self):
        r = self.client.post(LIST_URL, PAYLOAD, format='json')
        self.assertEqual(r.status_code, status.HTTP_201_CREATED)
        obj = InternshipRequest.objects.get()
        self.assertEqual(obj.student, self.student)
        self.assertEqual(obj.status, 'PENDING')

    def test_create_ignores_client_supplied_status(self):
        r = self.client.post(LIST_URL, {**PAYLOAD, 'status': 'APPROVED'}, format='json')
        self.assertEqual(r.status_code, status.HTTP_201_CREATED)
        self.assertEqual(InternshipRequest.objects.get().status, 'PENDING')

    def test_create_missing_fields_returns_400(self):
        r = self.client.post(LIST_URL, {'company_name': 'Agoda'}, format='json')
        self.assertEqual(r.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('position', r.json())

    def test_retrieve_returns_200(self):
        obj = self.make_request()
        r = self.client.get(detail_url(obj.pk))
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertEqual(r.json()['company_name'], 'SCB')

    def test_retrieve_missing_returns_404(self):
        self.assertEqual(self.client.get(detail_url(999)).status_code, status.HTTP_404_NOT_FOUND)

    def test_put_updates_returns_200(self):
        obj = self.make_request()
        r = self.client.put(detail_url(obj.pk), {**PAYLOAD, 'company_name': 'LINE MAN'}, format='json')
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        obj.refresh_from_db()
        self.assertEqual(obj.company_name, 'LINE MAN')

    def test_patch_partial_update(self):
        obj = self.make_request()
        r = self.client.patch(detail_url(obj.pk), {'position': 'QA Intern'}, format='json')
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        obj.refresh_from_db()
        self.assertEqual(obj.position, 'QA Intern')

    def test_delete_returns_204(self):
        obj = self.make_request()
        r = self.client.delete(detail_url(obj.pk))
        self.assertEqual(r.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(InternshipRequest.objects.exists())

    def test_apiview_version_list_and_create(self):
        url = '/api/v1/apiview/internships/'
        self.assertEqual(self.client.get(url).status_code, status.HTTP_200_OK)
        r = self.client.post(url, PAYLOAD, format='json')
        self.assertEqual(r.status_code, status.HTTP_201_CREATED)
        self.assertEqual(self.client.post(url, {}, format='json').status_code, status.HTTP_400_BAD_REQUEST)


class ChallengeTests(APITestCase):
    """Lab 06 Advanced Challenges A, B, C."""

    def setUp(self):
        self.student = User.objects.create_user('stu', 'stu@example.com', 'Str0ng-Pass!42')
        self.client.force_authenticate(self.student)
        dates = {'start_date': datetime.date(2027, 6, 1), 'end_date': datetime.date(2027, 9, 30)}
        for name, st in [('A-Co', 'PENDING'), ('B-Co', 'APPROVED'), ('C-Co', 'REJECTED'), ('D-Co', 'APPROVED')]:
            InternshipRequest.objects.create(student=self.student, company_name=name,
                                             position='Intern', status=st, **dates)

    # Challenge A
    def test_student_is_nested_object(self):
        item = self.client.get(LIST_URL).json()[0]
        self.assertEqual(item['student'], {'id': self.student.pk, 'username': 'stu',
                                           'email': 'stu@example.com', 'role': 'No role assigned'})

    def test_post_still_works_without_student_field(self):
        r = self.client.post(LIST_URL, PAYLOAD, format='json')
        self.assertEqual(r.status_code, status.HTTP_201_CREATED)
        self.assertEqual(r.json()['student']['username'], 'stu')

    # Challenge B
    def test_filter_by_status(self):
        r = self.client.get(LIST_URL, {'status': 'APPROVED'})
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertEqual(sorted(i['company_name'] for i in r.json()), ['B-Co', 'D-Co'])

    def test_filter_is_case_insensitive(self):
        self.assertEqual(len(self.client.get(LIST_URL, {'status': 'pending'}).json()), 1)

    def test_no_filter_returns_all(self):
        self.assertEqual(len(self.client.get(LIST_URL).json()), 4)

    def test_unknown_status_returns_400(self):
        r = self.client.get(LIST_URL, {'status': 'MAYBE'})
        self.assertEqual(r.status_code, status.HTTP_400_BAD_REQUEST)

    # Challenge C
    def test_end_before_start_rejected(self):
        r = self.client.post(LIST_URL, {**PAYLOAD, 'start_date': '2027-09-30', 'end_date': '2027-06-01'},
                             format='json')
        self.assertEqual(r.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('end_date', r.json())

    def test_same_day_rejected(self):
        r = self.client.post(LIST_URL, {**PAYLOAD, 'start_date': '2027-06-01', 'end_date': '2027-06-01'},
                             format='json')
        self.assertEqual(r.status_code, status.HTTP_400_BAD_REQUEST)

    def test_patch_checked_against_saved_date(self):
        obj = InternshipRequest.objects.first()
        r = self.client.patch(detail_url(obj.pk), {'start_date': '2027-12-01'}, format='json')
        self.assertEqual(r.status_code, status.HTTP_400_BAD_REQUEST)
