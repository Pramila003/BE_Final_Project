"""
Database Models for Smart Exam Evaluator
"""
from django.db import models
from django.contrib.auth.models import User
from django.core.validators import FileExtensionValidator
from django.utils import timezone

class StudentProfile(models.Model):
    """Extended Student Profile"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='student_profile')
    enrollment_number = models.CharField(max_length=50, unique=True)
    semester = models.IntegerField(default=1)
    branch = models.CharField(max_length=100, default='CSE')
    phone = models.CharField(max_length=15, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username} - {self.enrollment_number}"

    class Meta:
        verbose_name_plural = "Student Profiles"


class TeacherProfile(models.Model):
    """Extended Teacher Profile"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='teacher_profile')
    employee_id = models.CharField(max_length=50, unique=True)
    department = models.CharField(max_length=100)
    specialization = models.CharField(max_length=200, blank=True)
    phone = models.CharField(max_length=15, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username} - {self.employee_id}"

    class Meta:
        verbose_name_plural = "Teacher Profiles"


class Exam(models.Model):
    """Exam Model"""
    EXAM_STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('published', 'Published'),
        ('closed', 'Closed'),
    ]

    title = models.CharField(max_length=200)
    subject = models.CharField(max_length=100)
    teacher = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_exams', limit_choices_to={'is_staff': True})
    description = models.TextField(blank=True)
    total_marks = models.IntegerField(default=100)
    duration = models.IntegerField(help_text="Duration in minutes", default=60)
    status = models.CharField(max_length=20, choices=EXAM_STATUS_CHOICES, default='draft')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    exam_date = models.DateTimeField()
    
    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} - {self.subject}"


class QuestionPaper(models.Model):
    """Question Paper Model"""
    exam = models.OneToOneField(Exam, on_delete=models.CASCADE, related_name='question_paper')
    file = models.FileField(
        upload_to='question_papers/',
        validators=[FileExtensionValidator(allowed_extensions=['pdf', 'doc', 'docx', 'jpg', 'jpeg', 'png'])]
    )
    extracted_text = models.TextField(blank=True, help_text="Extracted text from OCR")
    uploaded_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Question Paper - {self.exam.title}"

    class Meta:
        verbose_name_plural = "Question Papers"


class AnswerSheet(models.Model):
    """Student Answer Sheet Model"""
    ANSWER_STATUS_CHOICES = [
        ('uploaded', 'Uploaded'),
        ('processing', 'Processing'),
        ('evaluated', 'Evaluated'),
        ('reviewed', 'Reviewed'),
    ]

    exam = models.ForeignKey(Exam, on_delete=models.CASCADE, related_name='answer_sheets')
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='answer_sheets', limit_choices_to={'is_staff': False})
    file = models.FileField(
        upload_to='answer_sheets/',
        validators=[FileExtensionValidator(allowed_extensions=['pdf', 'doc', 'docx', 'jpg', 'jpeg', 'png'])]
    )
    extracted_text = models.TextField(blank=True, help_text="Extracted text from OCR")
    status = models.CharField(max_length=20, choices=ANSWER_STATUS_CHOICES, default='uploaded')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    processed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ('exam', 'student')
        ordering = ['-uploaded_at']

    def __str__(self):
        return f"{self.exam.title} - {self.student.username}"


class EvaluationCriteria(models.Model):
    """Evaluation Criteria for Answer Evaluation"""
    exam = models.OneToOneField(Exam, on_delete=models.CASCADE, related_name='evaluation_criteria')
    keywords = models.TextField(help_text="Comma-separated keywords for keyword matching")
    model_answer = models.TextField(help_text="Model/expected answer for text similarity")
    criteria_description = models.TextField(blank=True)
    auto_evaluation_weight = models.FloatField(default=0.5, help_text="Weight for automated evaluation (0-1)")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Criteria - {self.exam.title}"

    class Meta:
        verbose_name_plural = "Evaluation Criteria"


class Result(models.Model):
    """Exam Result Model"""
    answer_sheet = models.OneToOneField(AnswerSheet, on_delete=models.CASCADE, related_name='result')
    obtained_marks = models.FloatField(default=0)
    auto_marks = models.FloatField(default=0, help_text="Marks from automated evaluation")
    teacher_marks = models.FloatField(null=True, blank=True, help_text="Marks given by teacher")
    percentage = models.FloatField(default=0)
    grade = models.CharField(max_length=2, default='F')
    feedback = models.TextField(blank=True)
    teacher_feedback = models.TextField(blank=True, help_text="Teacher's additional feedback")
    evaluated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='evaluated_results')
    evaluated_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def calculate_grade(self):
        """Calculate grade based on percentage"""
        if self.percentage >= 90:
            return 'A'
        elif self.percentage >= 80:
            return 'B'
        elif self.percentage >= 70:
            return 'C'
        elif self.percentage >= 50:
            return 'D'
        else:
            return 'F'

    @property
    def is_pass(self):
        """Return whether the result is passing."""
        return self.percentage >= 50

    def save(self, *args, **kwargs):
        """Override save to calculate percentage and grade"""
        max_marks = self.answer_sheet.exam.total_marks
        if max_marks > 0:
            self.percentage = (self.obtained_marks / max_marks) * 100
        self.grade = self.calculate_grade()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Result - {self.answer_sheet.student.username} - {self.obtained_marks}/{self.answer_sheet.exam.total_marks}"

    class Meta:
        ordering = ['-created_at']


class CareerRoadmap(models.Model):
    """Career Roadmap for Student Improvement"""
    student = models.OneToOneField(User, on_delete=models.CASCADE, related_name='career_roadmap', limit_choices_to={'is_staff': False})
    weak_subjects = models.TextField(help_text="Identified weak areas (JSON format)")
    strong_subjects = models.TextField(help_text="Strong areas (JSON format)")
    recommended_courses = models.TextField(help_text="Recommended courses (JSON format)")
    recommended_resources = models.TextField(help_text="Recommended learning resources (JSON format)")
    career_suggestions = models.TextField(help_text="Career path suggestions based on performance")
    overall_performance_score = models.FloatField(default=0)
    generated_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Roadmap - {self.student.username}"

    class Meta:
        verbose_name_plural = "Career Roadmaps"


class EvaluationLog(models.Model):
    """Log for Tracking Evaluation Process"""
    answer_sheet = models.ForeignKey(AnswerSheet, on_delete=models.CASCADE, related_name='evaluation_logs')
    evaluation_type = models.CharField(max_length=50, choices=[('auto', 'Automated'), ('manual', 'Manual'), ('review', 'Review')])
    result = models.FloatField(help_text="Result/marks from this evaluation")
    method = models.CharField(max_length=50, help_text="Method used: keyword_match, nlp_similarity, etc.")
    details = models.TextField(blank=True, help_text="Additional details in JSON format")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Log - {self.answer_sheet.exam.title} - {self.evaluation_type}"

    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = "Evaluation Logs"
