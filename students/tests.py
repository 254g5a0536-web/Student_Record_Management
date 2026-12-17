from django.test import TestCase
from django.urls import reverse

from .forms import OTHER_DEPARTMENT, SUBJECTS_BY_DEPARTMENT, StudentForm
from .models import Student, StudentActivity, StudentSubjectMark


class StudentTests(TestCase):
    def setUp(self):
        self.student = Student.objects.create(
            roll_number='SRM-001',
            student_name='Asha Kumar',
            age=20,
            gender='Female',
            department='Computer Science',
            email='asha@example.com',
            phone='9876543210',
            marks=88.50,
        )

    def test_student_searches_by_name_or_roll_number(self):
        name_response = self.client.get(reverse('student_list'), {'q': 'asha'})
        roll_response = self.client.get(reverse('student_list'), {'q': 'srm-001'})

        self.assertContains(name_response, 'Asha Kumar')
        self.assertContains(roll_response, 'SRM-001')

    def test_delete_view_requires_post(self):
        url = reverse('delete_student', args=[self.student.pk])
        StudentSubjectMark.objects.create(
            student=self.student,
            subject='Computer Networks (CN)',
            marks=88,
        )

        get_response = self.client.get(url)
        self.assertEqual(get_response.status_code, 200)
        self.assertTrue(Student.objects.filter(pk=self.student.pk).exists())

        post_response = self.client.post(url)
        self.assertRedirects(post_response, reverse('student_list'))
        self.assertFalse(Student.objects.filter(pk=self.student.pk).exists())
        self.assertFalse(StudentSubjectMark.objects.exists())
        self.assertEqual(StudentActivity.objects.get().action, 'deleted')

    def test_dashboard_uses_student_records(self):
        response = self.client.get(reverse('dashboard'))

        self.assertContains(response, 'Total students')
        self.assertEqual(response.context['student_count'], 1)
        self.assertEqual(response.context['department_count'], 1)
        self.assertEqual(response.context['average_marks'], 88.5)

    def test_student_list_filters_by_department_and_gender(self):
        response = self.client.get(reverse('student_list'), {
            'department': 'Computer Science',
            'gender': 'Female',
        })

        self.assertContains(response, 'Asha Kumar')
        self.assertEqual(response.context['filtered_count'], 1)

    def test_student_list_sorts_and_paginates(self):
        for index in range(11):
            Student.objects.create(
                roll_number=f'SRM-{index + 10:03}',
                student_name=f'Student {index:02}',
                age=20,
                gender='Other',
                department='Engineering',
                email=f'student{index}@example.com',
                phone='1234567890',
                marks=index,
            )

        response = self.client.get(reverse('student_list'), {'sort': '-marks', 'page': 2})

        self.assertEqual(len(response.context['students']), 2)
        self.assertEqual(response.context['students'][0].marks, 1)

    def test_student_detail_shows_record(self):
        StudentSubjectMark.objects.create(
            student=self.student,
            subject='Computer Networks (CN)',
            marks=88,
        )
        response = self.client.get(reverse('student_detail', args=[self.student.pk]))

        self.assertContains(response, self.student.email)
        self.assertContains(response, self.student.phone)
        self.assertContains(response, 'Computer Networks (CN)')

    def test_successful_registration_creates_activity(self):
        response = self.client.post(reverse('add_student'), {
            'roll_number': 'SRM-002',
            'student_name': 'Maya Rao',
            'age': 19,
            'gender': 'Female',
            'department': 'Computer Science',
            'email': 'maya@example.com',
            'phone': '9876543211',
            'subject_name': ['Computer Networks (CN)', 'Operating Systems'],
            'subject_mark': ['92', '88'],
        })

        self.assertRedirects(response, reverse('student_list'))
        self.assertEqual(StudentActivity.objects.get().action, 'created')
        student = Student.objects.get(roll_number='SRM-002')
        self.assertEqual(student.marks, 90)
        self.assertEqual(student.subject_marks.count(), 2)

    def test_registration_rejects_subject_marks_above_100(self):
        response = self.client.post(reverse('add_student'), {
            'roll_number': 'SRM-002',
            'student_name': 'Maya Rao',
            'age': 19,
            'gender': 'Female',
            'department': 'Computer Science',
            'email': 'maya@example.com',
            'phone': '9876543211',
            'subject_name': ['Computer Networks (CN)'],
            'subject_mark': ['105'],
        })

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'marks must be between 0 and 100')
        self.assertFalse(Student.objects.filter(roll_number='SRM-002').exists())

    def test_edit_replaces_subject_marks_and_recalculates_average(self):
        StudentSubjectMark.objects.create(
            student=self.student,
            subject='Computer Networks (CN)',
            marks=75,
        )
        StudentSubjectMark.objects.create(
            student=self.student,
            subject='Operating Systems',
            marks=85,
        )

        response = self.client.post(reverse('edit_student', args=[self.student.pk]), {
            'roll_number': self.student.roll_number,
            'student_name': self.student.student_name,
            'age': self.student.age,
            'gender': self.student.gender,
            'department': self.student.department,
            'email': self.student.email,
            'phone': self.student.phone,
            'subject_name': ['Computer Networks (CN)'],
            'subject_mark': ['95'],
        })

        self.assertRedirects(response, reverse('student_list'))
        self.student.refresh_from_db()
        self.assertEqual(self.student.marks, 95)
        self.assertEqual(self.student.subject_marks.count(), 1)

    def test_student_form_rejects_zero_age(self):
        form = StudentForm(data={
            'roll_number': 'SRM-002',
            'student_name': 'Maya Rao',
            'age': 0,
            'gender': 'Female',
            'department': 'Computer Science',
            'email': 'maya@example.com',
            'phone': '9876543211',
            'marks': '92',
        })

        self.assertFalse(form.is_valid())
        self.assertIn('Age must be at least 1.', form.errors['age'])

    def test_department_dropdown_includes_common_and_existing_departments(self):
        form = StudentForm()
        choices = dict(form.fields['department'].choices)

        self.assertIn('Computer Science', choices)
        self.assertIn('Information Technology', choices)
        self.assertIn(self.student.department, choices)
        self.assertIn(OTHER_DEPARTMENT, choices)

    def test_other_department_can_be_entered(self):
        form = StudentForm(data={
            'roll_number': 'SRM-002',
            'student_name': 'Maya Rao',
            'age': 19,
            'gender': 'Female',
            'department': OTHER_DEPARTMENT,
            'department_other': 'Environmental Engineering',
            'email': 'maya@example.com',
            'phone': '9876543211',
            'marks': '92',
        })

        self.assertTrue(form.is_valid(), form.errors)
        student = form.save()
        self.assertEqual(student.department, 'Environmental Engineering')

    def test_other_department_requires_a_name(self):
        form = StudentForm(data={
            'roll_number': 'SRM-002',
            'student_name': 'Maya Rao',
            'age': 19,
            'gender': 'Female',
            'department': OTHER_DEPARTMENT,
            'department_other': '',
            'email': 'maya@example.com',
            'phone': '9876543211',
            'marks': '92',
        })

        self.assertFalse(form.is_valid())
        self.assertIn('department_other', form.errors)

    def test_subject_catalogs_are_department_specific(self):
        computer_science = SUBJECTS_BY_DEPARTMENT['computer science']
        mechanical = SUBJECTS_BY_DEPARTMENT['mechanical engineering']

        self.assertIn('Computer Networks (CN)', computer_science)
        self.assertNotEqual(computer_science, mechanical)
