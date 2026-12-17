from django import forms

from .models import Student


DEPARTMENT_OPTIONS = (
    'Computer Science',
    'Information Technology',
    'Computer Engineering',
    'Artificial Intelligence and Data Science',
    'Artificial Intelligence and Machine Learning',
    'Data Science',
    'Cyber Security',
    'Electronics and Communication Engineering',
    'Electrical and Electronics Engineering',
    'Electrical Engineering',
    'Mechanical Engineering',
    'Civil Engineering',
    'Chemical Engineering',
    'Biotechnology',
    'Business Administration',
    'Commerce',
    'Mathematics',
    'Physics',
    'Chemistry',
    'English',
    'Agriculture',
    'Pharmacy',
    'Nursing',
    'Law',
)
OTHER_DEPARTMENT = '__other__'

SUBJECTS_BY_DEPARTMENT = {
    'computer science': (
        'Data Structures and Algorithms',
        'Database Management Systems (DBMS)',
        'Computer Networks (CN)',
        'Operating Systems',
        'Software Engineering',
    ),
    'information technology': (
        'Database Management Systems (DBMS)',
        'Computer Networks (CN)',
        'Web Technologies',
        'Cloud Computing',
        'Information Security',
    ),
    'computer engineering': (
        'Data Structures and Algorithms',
        'Computer Organization',
        'Computer Networks (CN)',
        'Operating Systems',
        'Embedded Systems',
    ),
    'artificial intelligence and data science': (
        'Python Programming',
        'Probability and Statistics',
        'Machine Learning',
        'Data Mining',
        'Data Visualization',
    ),
    'artificial intelligence and machine learning': (
        'Python Programming',
        'Linear Algebra and Statistics',
        'Machine Learning',
        'Deep Learning',
        'Natural Language Processing',
    ),
    'data science': (
        'Python Programming',
        'Probability and Statistics',
        'Data Mining',
        'Data Visualization',
        'Machine Learning',
    ),
    'cyber security': (
        'Computer Networks (CN)',
        'Cryptography',
        'Network Security',
        'Ethical Hacking',
        'Digital Forensics',
    ),
    'electronics and communication engineering': (
        'Analog Circuits',
        'Digital Electronics',
        'Signals and Systems',
        'Communication Systems',
        'Microprocessors',
    ),
    'electrical and electronics engineering': (
        'Electrical Machines',
        'Power Systems',
        'Power Electronics',
        'Control Systems',
        'Electrical Measurements',
    ),
    'electrical engineering': (
        'Circuit Theory',
        'Electrical Machines',
        'Power Systems',
        'Control Systems',
        'Power Electronics',
    ),
    'mechanical engineering': (
        'Thermodynamics',
        'Fluid Mechanics',
        'Manufacturing Technology',
        'Machine Design',
        'Heat Transfer',
    ),
    'civil engineering': (
        'Structural Analysis',
        'Geotechnical Engineering',
        'Surveying',
        'Transportation Engineering',
        'Environmental Engineering',
    ),
    'chemical engineering': (
        'Chemical Process Calculations',
        'Heat Transfer',
        'Mass Transfer',
        'Chemical Reaction Engineering',
        'Process Control',
    ),
    'biotechnology': (
        'Cell Biology',
        'Genetics',
        'Biochemistry',
        'Microbiology',
        'Bioprocess Engineering',
    ),
    'business administration': (
        'Principles of Management',
        'Marketing',
        'Financial Management',
        'Human Resource Management',
        'Business Analytics',
    ),
    'commerce': (
        'Financial Accounting',
        'Corporate Accounting',
        'Business Law',
        'Cost Accounting',
        'Taxation',
    ),
    'mathematics': (
        'Algebra',
        'Calculus',
        'Real Analysis',
        'Differential Equations',
        'Statistics',
    ),
    'physics': (
        'Classical Mechanics',
        'Electromagnetism',
        'Quantum Mechanics',
        'Thermodynamics',
        'Optics',
    ),
    'chemistry': (
        'Organic Chemistry',
        'Inorganic Chemistry',
        'Physical Chemistry',
        'Analytical Chemistry',
        'Biochemistry',
    ),
    'english': (
        'Literature',
        'Language and Linguistics',
        'Literary Criticism',
        'Creative Writing',
    ),
    'agriculture': (
        'Agronomy',
        'Soil Science',
        'Plant Pathology',
        'Agricultural Economics',
        'Horticulture',
    ),
    'pharmacy': (
        'Pharmaceutics',
        'Pharmacology',
        'Pharmaceutical Chemistry',
        'Pharmacognosy',
        'Clinical Pharmacy',
    ),
    'nursing': (
        'Fundamentals of Nursing',
        'Medical-Surgical Nursing',
        'Community Health Nursing',
        'Pharmacology',
        'Nursing Research',
    ),
    'law': (
        'Constitutional Law',
        'Criminal Law',
        'Contract Law',
        'Legal Research',
        'Civil Procedure',
    ),
}


class StudentForm(forms.ModelForm):
    department = forms.ChoiceField(
        choices=[('', 'Select a department')],
        widget=forms.Select(attrs={
            'class': 'form-select',
            'data-department-select': '',
        }),
    )
    department_other = forms.CharField(
        required=False,
        label='Department name',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter department name',
            'autocomplete': 'organization-title',
        }),
    )

    class Meta:
        model = Student
        fields = [
            'roll_number',
            'student_name',
            'age',
            'gender',
            'department',
            'email',
            'phone',
            'marks',
        ]
        widgets = {
            'roll_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter roll number'}),
            'student_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter student name'}),
            'age': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Enter age', 'min': 1}),
            'gender': forms.Select(attrs={'class': 'form-select'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'student@example.com'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter phone number'}),
            'marks': forms.HiddenInput(),
        }
        labels = {
            'roll_number': 'Roll Number',
            'student_name': 'Student Name',
            'age': 'Age',
            'gender': 'Gender',
            'department': 'Department',
            'email': 'Email',
            'phone': 'Phone',
            'marks': 'Marks',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['marks'].required = False
        existing_departments = list(
            Student.objects.order_by('department')
            .values_list('department', flat=True)
            .distinct()
        )
        options = []
        seen = set()
        for department in existing_departments + list(DEPARTMENT_OPTIONS):
            normalized = department.casefold()
            if normalized not in seen:
                label = department.title() if department.isupper() else department
                options.append((department, label))
                seen.add(normalized)
        options.append((OTHER_DEPARTMENT, 'Other / enter a new department'))
        self.fields['department'].choices = [('', 'Select a department')] + options

    def clean_age(self):
        age = self.cleaned_data['age']
        if age < 1:
            raise forms.ValidationError('Age must be at least 1.')
        return age

    def clean(self):
        cleaned_data = super().clean()
        if cleaned_data.get('marks') is None:
            cleaned_data['marks'] = self.instance.marks if self.instance.pk else 0
        if cleaned_data.get('department') == OTHER_DEPARTMENT:
            department_other = cleaned_data.get('department_other', '').strip()
            if department_other:
                cleaned_data['department'] = department_other
            else:
                self.add_error('department_other', 'Enter the new department name.')
        return cleaned_data
