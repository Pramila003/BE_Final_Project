"""
Forms for Smart Exam Evaluator
"""
from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import (
    StudentProfile, TeacherProfile, Exam, QuestionPaper, AnswerSheet,
    EvaluationCriteria, Result, CareerRoadmap
)


class StudentSignUpForm(UserCreationForm):
    """Student Registration Form"""
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=100, required=True)
    last_name = forms.CharField(max_length=100, required=True)
    enrollment_number = forms.CharField(max_length=50, required=True)
    semester = forms.IntegerField(initial=1)
    branch = forms.CharField(max_length=100, initial='CSE')
    phone = forms.CharField(max_length=15, required=False)

    class Meta:
        model = User
        fields = ('username', 'email', 'first_name', 'last_name', 'password1', 'password2')

    def clean_enrollment_number(self):
        enrollment = self.cleaned_data.get('enrollment_number')
        if StudentProfile.objects.filter(enrollment_number=enrollment).exists():
            raise forms.ValidationError("This enrollment number is already registered.")
        return enrollment

    def save(self, commit=True):
        user = super().save(commit=False)
        if commit:
            user.save()
            StudentProfile.objects.create(
                user=user,
                enrollment_number=self.cleaned_data['enrollment_number'],
                semester=self.cleaned_data['semester'],
                branch=self.cleaned_data['branch'],
                phone=self.cleaned_data.get('phone', '')
            )
        return user


class TeacherSignUpForm(UserCreationForm):
    """Teacher Registration Form"""
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=100, required=True)
    last_name = forms.CharField(max_length=100, required=True)
    employee_id = forms.CharField(max_length=50, required=True)
    department = forms.CharField(max_length=100, required=True)
    specialization = forms.CharField(max_length=200, required=False)
    phone = forms.CharField(max_length=15, required=False)

    class Meta:
        model = User
        fields = ('username', 'email', 'first_name', 'last_name', 'password1', 'password2')

    def clean_employee_id(self):
        employee_id = self.cleaned_data.get('employee_id')
        if TeacherProfile.objects.filter(employee_id=employee_id).exists():
            raise forms.ValidationError("This employee ID is already registered.")
        return employee_id

    def save(self, commit=True):
        user = super().save(commit=False)
        if commit:
            user.is_staff = True
            user.save()
            TeacherProfile.objects.create(
                user=user,
                employee_id=self.cleaned_data['employee_id'],
                department=self.cleaned_data['department'],
                specialization=self.cleaned_data.get('specialization', ''),
                phone=self.cleaned_data.get('phone', '')
            )
        return user


class ExamForm(forms.ModelForm):
    """Create/Edit Exam Form"""
    class Meta:
        model = Exam
        fields = ('title', 'subject', 'description', 'total_marks', 'duration', 'status', 'exam_date')
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Exam Title'}),
            'subject': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Subject Name'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Description'}),
            'total_marks': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Total Marks'}),
            'duration': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Duration (minutes)'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
            'exam_date': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
        }


class QuestionPaperForm(forms.ModelForm):
    """Upload Question Paper Form"""
    class Meta:
        model = QuestionPaper
        fields = ('file',)
        widgets = {
            'file': forms.FileInput(attrs={'class': 'form-control', 'accept': '.pdf,.doc,.docx,.jpg,.jpeg,.png'}),
        }


class AnswerSheetForm(forms.ModelForm):
    """Upload Answer Sheet Form"""
    class Meta:
        model = AnswerSheet
        fields = ('file',)
        widgets = {
            'file': forms.FileInput(attrs={'class': 'form-control', 'accept': '.pdf,.doc,.docx,.jpg,.jpeg,.png'}),
        }


class EvaluationCriteriaForm(forms.ModelForm):
    """Define Evaluation Criteria Form"""
    class Meta:
        model = EvaluationCriteria
        fields = ('keywords', 'model_answer', 'criteria_description', 'auto_evaluation_weight')
        widgets = {
            'keywords': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Enter keywords separated by commas'}),
            'model_answer': forms.Textarea(attrs={'class': 'form-control', 'rows': 6, 'placeholder': 'Enter model/expected answer'}),
            'criteria_description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Describe evaluation criteria'}),
            'auto_evaluation_weight': forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'max': 1, 'step': 0.1}),
        }


class ResultForm(forms.ModelForm):
    """Review/Edit Result Form"""
    class Meta:
        model = Result
        fields = ('teacher_marks', 'teacher_feedback')
        widgets = {
            'teacher_marks': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Marks'}),
            'teacher_feedback': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Your feedback/comments'}),
        }


class StudentProfileForm(forms.ModelForm):
    """Update Student Profile Form"""
    class Meta:
        model = StudentProfile
        fields = ('enrollment_number', 'semester', 'branch', 'phone')
        widgets = {
            'enrollment_number': forms.TextInput(attrs={'class': 'form-control', 'readonly': True}),
            'semester': forms.NumberInput(attrs={'class': 'form-control'}),
            'branch': forms.TextInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
        }


class UserProfileForm(forms.ModelForm):
    """Update User Profile Form"""
    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'email')
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
        }
