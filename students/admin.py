from django.contrib import admin

from .models import StudentActivity, StudentSubjectMark


@admin.register(StudentSubjectMark)
class StudentSubjectMarkAdmin(admin.ModelAdmin):
    list_display = ('student', 'subject', 'marks')
    search_fields = ('student__student_name', 'student__roll_number', 'subject')


@admin.register(StudentActivity)
class StudentActivityAdmin(admin.ModelAdmin):
    list_display = ('action', 'student_name', 'roll_number', 'created_at')
    list_filter = ('action',)
    search_fields = ('student_name', 'roll_number')
