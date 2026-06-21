"""
Django Admin Configuration for Smart Exam Evaluator
"""
from django.contrib import admin
from .models import (
    StudentProfile, TeacherProfile, Exam, QuestionPaper, AnswerSheet,
    EvaluationCriteria, Result, CareerRoadmap, EvaluationLog
)


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'enrollment_number', 'semester', 'branch']
    list_filter = ['semester', 'branch', 'created_at']
    search_fields = ['user__username', 'enrollment_number']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(TeacherProfile)
class TeacherProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'employee_id', 'department', 'specialization']
    list_filter = ['department', 'created_at']
    search_fields = ['user__username', 'employee_id']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Exam)
class ExamAdmin(admin.ModelAdmin):
    list_display = ['title', 'subject', 'teacher', 'total_marks', 'status', 'exam_date']
    list_filter = ['status', 'subject', 'created_at', 'exam_date']
    search_fields = ['title', 'subject', 'teacher__username']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'subject', 'teacher', 'description')
        }),
        ('Exam Details', {
            'fields': ('total_marks', 'duration', 'exam_date', 'status')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(QuestionPaper)
class QuestionPaperAdmin(admin.ModelAdmin):
    list_display = ['exam', 'file', 'uploaded_at']
    list_filter = ['uploaded_at', 'exam__subject']
    search_fields = ['exam__title']
    readonly_fields = ['uploaded_at', 'updated_at']


@admin.register(AnswerSheet)
class AnswerSheetAdmin(admin.ModelAdmin):
    list_display = ['exam', 'student', 'status', 'uploaded_at']
    list_filter = ['status', 'uploaded_at', 'exam__subject']
    search_fields = ['exam__title', 'student__username']
    readonly_fields = ['uploaded_at', 'updated_at', 'processed_at']
    fieldsets = (
        ('Answer Details', {
            'fields': ('exam', 'student', 'file', 'status')
        }),
        ('Extracted Content', {
            'fields': ('extracted_text',),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('uploaded_at', 'updated_at', 'processed_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(EvaluationCriteria)
class EvaluationCriteriaAdmin(admin.ModelAdmin):
    list_display = ['exam', 'auto_evaluation_weight', 'created_at']
    list_filter = ['created_at', 'auto_evaluation_weight']
    search_fields = ['exam__title']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Result)
class ResultAdmin(admin.ModelAdmin):
    list_display = ['answer_sheet', 'obtained_marks', 'grade', 'percentage', 'evaluated_at']
    list_filter = ['grade', 'created_at', 'evaluated_at']
    search_fields = ['answer_sheet__exam__title', 'answer_sheet__student__username', 'evaluated_by__username']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('Answer Sheet', {
            'fields': ('answer_sheet',)
        }),
        ('Marks', {
            'fields': ('auto_marks', 'teacher_marks', 'obtained_marks', 'percentage', 'grade')
        }),
        ('Feedback', {
            'fields': ('feedback', 'teacher_feedback')
        }),
        ('Evaluation', {
            'fields': ('evaluated_by', 'evaluated_at')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(CareerRoadmap)
class CareerRoadmapAdmin(admin.ModelAdmin):
    list_display = ['student', 'overall_performance_score', 'updated_at']
    list_filter = ['updated_at', 'overall_performance_score']
    search_fields = ['student__username']
    readonly_fields = ['generated_at', 'updated_at']


@admin.register(EvaluationLog)
class EvaluationLogAdmin(admin.ModelAdmin):
    list_display = ['answer_sheet', 'evaluation_type', 'method', 'result', 'created_at']
    list_filter = ['evaluation_type', 'method', 'created_at']
    search_fields = ['answer_sheet__exam__title', 'answer_sheet__student__username']
    readonly_fields = ['created_at']
