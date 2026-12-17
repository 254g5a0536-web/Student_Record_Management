import json
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

from django.core.paginator import Paginator
from django.contrib import messages
from django.db import transaction
from django.db.models import Avg, Count, Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import SUBJECTS_BY_DEPARTMENT, StudentForm
from .models import Student, StudentActivity, StudentSubjectMark


def _subject_rows_for_form(request, student=None):
    if request.method == 'POST':
        subjects = request.POST.getlist('subject_name')
        marks = request.POST.getlist('subject_mark')
        return [
            {
                'subject': subjects[index] if index < len(subjects) else '',
                'marks': marks[index] if index < len(marks) else '',
            }
            for index in range(max(len(subjects), len(marks)))
        ]
    if student:
        return list(student.subject_marks.values('subject', 'marks'))
    return []


def _parse_subject_marks(request):
    subjects = request.POST.getlist('subject_name')
    marks = request.POST.getlist('subject_mark')
    errors = []
    parsed_marks = []
    seen_subjects = set()

    if len(subjects) != len(marks):
        errors.append('Each subject must have a matching marks value.')

    for index in range(max(len(subjects), len(marks))):
        subject = subjects[index].strip() if index < len(subjects) else ''
        value = marks[index].strip() if index < len(marks) else ''

        if not subject and not value:
            continue
        if not subject:
            errors.append(f'Subject {index + 1} needs a name.')
            continue
        if len(subject) > 100:
            errors.append(f'{subject[:40]}: subject names must be 100 characters or fewer.')
            continue
        normalized_subject = subject.casefold()
        if normalized_subject in seen_subjects:
            errors.append(f'{subject}: subject names must be unique.')
            continue
        seen_subjects.add(normalized_subject)

        if not value:
            errors.append(f'Enter marks for {subject}.')
            continue
        try:
            subject_marks = Decimal(value)
        except InvalidOperation:
            errors.append(f'{subject}: enter a valid marks value.')
            continue
        if not subject_marks.is_finite():
            errors.append(f'{subject}: enter a valid marks value.')
            continue
        if subject_marks < 0 or subject_marks > 100:
            errors.append(f'{subject}: marks must be between 0 and 100.')
            continue
        if subject_marks.as_tuple().exponent < -2 or len(subject_marks.as_tuple().digits) > 5:
            errors.append(f'{subject}: marks can have at most two decimal places.')
            continue

        parsed_marks.append((subject, subject_marks))

    if not parsed_marks and not errors:
        errors.append('Add at least one subject and enter its marks.')
    return parsed_marks, errors


def _save_subject_marks(student, subject_rows):
    student.subject_marks.all().delete()
    StudentSubjectMark.objects.bulk_create([
        StudentSubjectMark(student=student, subject=subject, marks=marks)
        for subject, marks in subject_rows
    ])
    average = sum((marks for _, marks in subject_rows), Decimal('0')) / len(subject_rows)
    student.marks = average.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    student.save(update_fields=['marks'])


def _student_form_context(request, form, title, student=None, subject_errors=None):
    return {
        'form': form,
        'title': title,
        'initial_subject_marks': _subject_rows_for_form(request, student),
        'subject_catalog': SUBJECTS_BY_DEPARTMENT,
        'subject_errors': subject_errors or [],
    }


def dashboard(request):
    students = Student.objects.all()
    department_data = list(
        students.values('department').annotate(count=Count('pk')).order_by('-count', 'department')
    )
    department_data_json = json.dumps([
        {'label': item['department'], 'value': item['count']}
        for item in department_data
    ])
    recent_students = students.order_by('-pk')[:5]

    return render(request, 'students/dashboard.html', {
        'student_count': students.count(),
        'active_student_count': students.count(),
        'department_count': len(department_data),
        'average_marks': students.aggregate(average=Avg('marks'))['average'],
        'department_data': department_data,
        'department_data_json': department_data_json,
        'recent_students': recent_students,
        'activities': StudentActivity.objects.all()[:6],
    })


def student_list(request):
    query = request.GET.get('q', '').strip()
    department = request.GET.get('department', '').strip()
    gender = request.GET.get('gender', '').strip()
    sort = request.GET.get('sort', 'student_name')
    sort_options = {
        'student_name': 'student_name',
        '-student_name': '-student_name',
        'roll_number': 'roll_number',
        '-roll_number': '-roll_number',
        'department': 'department',
        '-department': '-department',
        'marks': 'marks',
        '-marks': '-marks',
    }
    students = Student.objects.all()

    if query:
        students = students.filter(
            Q(student_name__icontains=query)
            | Q(roll_number__icontains=query)
            | Q(email__icontains=query)
        )
    if department:
        students = students.filter(department=department)
    if gender in dict(Student.GENDER_CHOICES):
        students = students.filter(gender=gender)

    sort_field = sort_options.get(sort, 'student_name')
    students = students.order_by(sort_field, 'pk')
    filtered_count = students.count()
    page_obj = Paginator(students, 10).get_page(request.GET.get('page'))

    return render(request, 'students/student_list.html', {
        'students': page_obj.object_list,
        'page_obj': page_obj,
        'query': query,
        'student_count': Student.objects.count(),
        'filtered_count': filtered_count,
        'department_filter': department,
        'gender_filter': gender,
        'sort': sort if sort in sort_options else 'student_name',
        'departments': Student.objects.order_by().values_list('department', flat=True).distinct(),
        'gender_choices': Student.GENDER_CHOICES,
    })


def student_detail(request, student_id):
    student = get_object_or_404(Student, pk=student_id)
    return render(request, 'students/student_detail.html', {
        'student': student,
        'subject_marks': student.subject_marks.all(),
    })


@transaction.atomic
def add_student(request):
    subject_errors = []
    if request.method == 'POST':
        form = StudentForm(request.POST)
        subject_rows, subject_errors = _parse_subject_marks(request)
        if form.is_valid() and not subject_errors:
            student = form.save(commit=False)
            student.save()
            _save_subject_marks(student, subject_rows)
            StudentActivity.objects.create(
                action='created',
                student_name=student.student_name,
                roll_number=student.roll_number,
            )
            messages.success(request, 'Student added successfully.')
            return redirect('student_list')
        messages.error(request, 'Please correct the errors below.')
    else:
        form = StudentForm()

    return render(request, 'students/student_form.html', {
        **_student_form_context(request, form, 'Add Student', subject_errors=subject_errors),
    })


@transaction.atomic
def edit_student(request, student_id):
    student = get_object_or_404(Student, pk=student_id)
    subject_errors = []

    if request.method == 'POST':
        form = StudentForm(request.POST, instance=student)
        subject_rows, subject_errors = _parse_subject_marks(request)
        if form.is_valid() and not subject_errors:
            student = form.save(commit=False)
            student.save()
            _save_subject_marks(student, subject_rows)
            StudentActivity.objects.create(
                action='updated',
                student_name=student.student_name,
                roll_number=student.roll_number,
            )
            messages.success(request, 'Student updated successfully.')
            return redirect('student_list')
        messages.error(request, 'Please correct the errors below.')
    else:
        form = StudentForm(instance=student)

    return render(request, 'students/student_form.html', {
        **_student_form_context(request, form, 'Edit Student', student, subject_errors),
    })


@transaction.atomic
def delete_student(request, student_id):
    student = get_object_or_404(Student, pk=student_id)

    if request.method == 'POST':
        StudentActivity.objects.create(
            action='deleted',
            student_name=student.student_name,
            roll_number=student.roll_number,
        )
        student.delete()
        messages.success(request, 'Student deleted successfully.')
        return redirect('student_list')

    return render(request, 'students/student_confirm_delete.html', {'student': student})
