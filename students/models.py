from django.db import models
from django.core.validators import MaxValueValidator, MinValueValidator


class Student(models.Model):
    GENDER_CHOICES = [
        ('Male', 'Male'),
        ('Female', 'Female'),
        ('Other', 'Other'),
    ]

    roll_number = models.CharField(max_length=20, unique=True)
    student_name = models.CharField(max_length=100)
    age = models.PositiveIntegerField()
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES)
    department = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=15)
    marks = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )

    def __str__(self):
        return f"{self.roll_number} - {self.student_name}"


class StudentActivity(models.Model):
    ACTION_CHOICES = [
        ('created', 'Student added'),
        ('updated', 'Student updated'),
        ('deleted', 'Student deleted'),
    ]

    action = models.CharField(max_length=10, choices=ACTION_CHOICES)
    student_name = models.CharField(max_length=100)
    roll_number = models.CharField(max_length=20)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at', '-pk']

    def __str__(self):
        return f"{self.get_action_display()}: {self.student_name}"


class StudentSubjectMark(models.Model):
    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name='subject_marks',
    )
    subject = models.CharField(max_length=100)
    marks = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )

    class Meta:
        ordering = ['subject']
        constraints = [
            models.UniqueConstraint(
                fields=['student', 'subject'],
                name='unique_student_subject_mark',
            ),
        ]

    def __str__(self):
        return f"{self.student.roll_number} - {self.subject}: {self.marks}"
