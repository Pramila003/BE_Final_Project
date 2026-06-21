"""
URL Configuration for examapp
"""
from django.urls import path
from . import views

urlpatterns = [
    # Home
    path('', views.home, name='home'),

    # Authentication
    path('auth/student-signup/', views.student_signup, name='student_signup'),
    path('auth/teacher-signup/', views.teacher_signup, name='teacher_signup'),
    path('auth/login/', views.login_view, name='login'),
    path('auth/logout/', views.logout_view, name='logout'),

    # Dashboard
    path('dashboard/', views.dashboard, name='dashboard'),
    path('student/dashboard/', views.student_dashboard, name='student_dashboard'),
    path('teacher/dashboard/', views.teacher_dashboard, name='teacher_dashboard'),

    # Profile
    path('profile/', views.profile, name='profile'),

    # Exams
    path('exams/', views.exam_list, name='exam_list'),
    path('exam/<int:pk>/', views.exam_detail, name='exam_detail'),
    path('exam/create/', views.create_exam, name='create_exam'),
    path('exam/<int:pk>/delete/', views.delete_exam, name='delete_exam'),

    # Question Papers
    path('exam/<int:exam_pk>/upload-question-paper/', views.upload_question_paper, name='upload_question_paper'),
    path('exam/<int:exam_pk>/view-question-paper/', views.view_question_paper, name='view_question_paper'),

    # Answer Sheets
    path('exam/<int:exam_pk>/submit-answer/', views.submit_answer_sheet, name='submit_answer_sheet'),
    path('answer-sheet/<int:pk>/', views.view_answer_sheet, name='view_answer_sheet'),

    # Evaluation
    path('exam/<int:exam_pk>/define-criteria/', views.define_evaluation_criteria, name='define_criteria'),
    path('answer-sheet/<int:answer_sheet_pk>/evaluate/', views.evaluate_answer_sheet, name='evaluate_answer_sheet'),
    path('answer-sheet/<int:answer_sheet_pk>/result/', views.view_result, name='view_result'),

    # Career Roadmap
    path('student/career-roadmap/', views.career_roadmap, name='career_roadmap'),

    # Results
    path('student/results/', views.student_results, name='student_results'),

    # Analytics
    path('exam/<int:exam_pk>/analytics/', views.exam_analytics, name='exam_analytics'),
]
