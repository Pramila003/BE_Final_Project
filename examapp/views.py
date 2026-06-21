"""
Views for Smart Exam Evaluator
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.conf import settings
from django.core.mail import send_mail
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.db.models import Q, Avg, Count, Max, Min
from django.utils import timezone
import json
from datetime import datetime

from .forms import (
    StudentSignUpForm, TeacherSignUpForm, ExamForm, QuestionPaperForm,
    AnswerSheetForm, EvaluationCriteriaForm, ResultForm, UserProfileForm,
    StudentProfileForm
)
from .models import (
    StudentProfile, TeacherProfile, Exam, QuestionPaper, AnswerSheet,
    EvaluationCriteria, Result, CareerRoadmap, EvaluationLog
)
from .utils import FileProcessor, TextProcessor, EvaluationEngine, CareerRoadmapGenerator


# ==================== Authentication Views ====================

def home(request):
    """Home Page"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'home.html')


def student_signup(request):
    """Student Registration"""
    if request.method == 'POST':
        form = StudentSignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, 'Account created successfully! Please login.')
            return redirect('login')
    else:
        form = StudentSignUpForm()
    return render(request, 'auth/student_signup.html', {'form': form})


def teacher_signup(request):
    """Teacher Registration"""
    if request.method == 'POST':
        form = TeacherSignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, 'Account created successfully! Please login.')
            return redirect('login')
    else:
        form = TeacherSignUpForm()
    return render(request, 'auth/teacher_signup.html', {'form': form})


def login_view(request):
    """User Login"""
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            messages.success(request, f'Welcome back, {user.username}!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password.')

    return render(request, 'auth/login.html')


def logout_view(request):
    """User Logout"""
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('home')


# ==================== Dashboard Views ====================

@login_required
def dashboard(request):
    """Redirect to appropriate dashboard based on user role"""
    if request.user.is_staff:
        return redirect('teacher_dashboard')
    else:
        return redirect('student_dashboard')


@login_required
def student_dashboard(request):
    """Student Dashboard"""
    if request.user.is_staff:
        return redirect('teacher_dashboard')

    student_profile = get_object_or_404(StudentProfile, user=request.user)
    exams = Exam.objects.filter(status='published')
    student_results = Result.objects.filter(answer_sheet__student=request.user)
    recent_results = student_results.order_by('-created_at')[:5]

    # Calculate statistics
    total_exams_attempted = student_results.count()
    avg_percentage = student_results.aggregate(Avg('percentage'))['percentage__avg'] or 0
    total_exams_available = exams.count()

    # Get pending exams
    submitted_exam_ids = AnswerSheet.objects.filter(
        student=request.user
    ).values_list('exam_id', flat=True)
    pending_exams = exams.exclude(id__in=submitted_exam_ids)

    context = {
        'student_profile': student_profile,
        'exams': exams,
        'pending_exams': pending_exams,
        'recent_results': recent_results,
        'total_exams_attempted': total_exams_attempted,
        'avg_percentage': round(avg_percentage, 2),
        'total_exams_available': total_exams_available,
    }
    return render(request, 'student/dashboard.html', context)


@login_required
def teacher_dashboard(request):
    """Teacher Dashboard"""
    if not request.user.is_staff:
        return redirect('student_dashboard')

    teacher_profile = get_object_or_404(TeacherProfile, user=request.user)
    exams = Exam.objects.filter(teacher=request.user)
    total_exams = exams.count()
    published_exams = exams.filter(status='published').count()

    # Get statistics
    total_answer_sheets = AnswerSheet.objects.filter(exam__teacher=request.user).count()
    evaluated_sheets = AnswerSheet.objects.filter(
        exam__teacher=request.user, status='evaluated'
    ).count()

    context = {
        'teacher_profile': teacher_profile,
        'exams': exams.order_by('-created_at')[:5],
        'total_exams': total_exams,
        'published_exams': published_exams,
        'total_answer_sheets': total_answer_sheets,
        'evaluated_sheets': evaluated_sheets,
    }
    return render(request, 'teacher/dashboard.html', context)


# ==================== Exam Management Views ====================

@login_required
def create_exam(request):
    """Create New Exam"""
    if not request.user.is_staff:
        messages.error(request, 'Only teachers can create exams.')
        return redirect('student_dashboard')

    if request.method == 'POST':
        form = ExamForm(request.POST)
        if form.is_valid():
            exam = form.save(commit=False)
            exam.teacher = request.user
            exam.save()
            messages.success(request, 'Exam created successfully!')
            return redirect('exam_detail', pk=exam.pk)
    else:
        form = ExamForm()

    return render(request, 'teacher/create_exam.html', {'form': form})


@login_required
def exam_detail(request, pk):
    """Exam Details Page"""
    exam = get_object_or_404(Exam, pk=pk)

    # Check permissions
    if not request.user.is_staff and not AnswerSheet.objects.filter(
        exam=exam, student=request.user
    ).exists():
        if exam.status != 'published':
            messages.error(request, 'Exam not available.')
            return redirect('student_dashboard')

    answer_sheets = AnswerSheet.objects.filter(exam=exam)
    has_submitted = AnswerSheet.objects.filter(exam=exam, student=request.user).exists() if not request.user.is_staff else False

    context = {
        'exam': exam,
        'answer_sheets': answer_sheets,
        'has_submitted': has_submitted,
    }
    return render(request, 'exam/exam_detail.html', context)


@login_required
def exam_list(request):
    """List All Exams"""
    if request.user.is_staff:
        exams = Exam.objects.filter(teacher=request.user)
    else:
        exams = Exam.objects.filter(status='published')

    search = request.GET.get('search', '')
    if search:
        exams = exams.filter(
            Q(title__icontains=search) | Q(subject__icontains=search)
        )

    context = {'exams': exams, 'search': search}
    return render(request, 'exam/exam_list.html', context)


@login_required
def delete_exam(request, pk):
    """Delete Exam"""
    exam = get_object_or_404(Exam, pk=pk)

    # Check if user is the teacher who created this exam
    if exam.teacher != request.user:
        messages.error(request, 'You are not authorized to delete this exam.')
        return redirect('teacher_dashboard')

    if request.method == 'POST':
        exam_title = exam.title
        # Delete the exam (cascade will handle related AnswerSheets, QuestionPaper, EvaluationCriteria, Results)
        exam.delete()
        messages.success(request, f'Exam "{exam_title}" has been deleted successfully!')
        return redirect('teacher_dashboard')
    
    # For GET requests, show confirmation
    context = {
        'exam': exam,
        'answer_sheets_count': AnswerSheet.objects.filter(exam=exam).count()
    }
    return render(request, 'teacher/delete_exam_confirm.html', context)


# ==================== Question Paper Views ====================

@login_required
def upload_question_paper(request, exam_pk):
    """Upload Question Paper"""
    exam = get_object_or_404(Exam, pk=exam_pk)

    if exam.teacher != request.user:
        messages.error(request, 'You are not authorized to upload question paper for this exam.')
        return redirect('exam_detail', pk=exam_pk)

    if request.method == 'POST':
        form = QuestionPaperForm(request.POST, request.FILES)
        if form.is_valid():
            question_paper = form.save(commit=False)
            question_paper.exam = exam

            # Extract text from file safely from uploaded file
            uploaded_file = request.FILES.get('file')
            if uploaded_file:
                question_paper.extracted_text = FileProcessor.extract_text_from_uploaded_file(uploaded_file)

            question_paper.save()
            messages.success(request, 'Question paper uploaded successfully!')
            return redirect('exam_detail', pk=exam_pk)
    else:
        form = QuestionPaperForm()

    return render(request, 'teacher/upload_question_paper.html', {
        'form': form,
        'exam': exam
    })


@login_required
def view_question_paper(request, exam_pk):
    """View Question Paper"""
    exam = get_object_or_404(Exam, pk=exam_pk)
    question_paper = get_object_or_404(QuestionPaper, exam=exam)

    context = {
        'exam': exam,
        'question_paper': question_paper,
    }
    return render(request, 'exam/view_question_paper.html', context)


# ==================== Answer Sheet Views ====================

@login_required
def submit_answer_sheet(request, exam_pk):
    """Submit Answer Sheet"""
    exam = get_object_or_404(Exam, pk=exam_pk)

    if request.user.is_staff:
        messages.error(request, 'Teachers cannot submit answer sheets.')
        return redirect('exam_detail', pk=exam_pk)

    # Check if exam is published
    if exam.status != 'published':
        messages.error(request, 'This exam is not available for submission.')
        return redirect('exam_detail', pk=exam_pk)

    # Check if already submitted
    if AnswerSheet.objects.filter(exam=exam, student=request.user).exists():
        messages.warning(request, 'You have already submitted an answer sheet for this exam.')
        return redirect('exam_detail', pk=exam_pk)

    if request.method == 'POST':
        form = AnswerSheetForm(request.POST, request.FILES)
        if form.is_valid():
            answer_sheet = form.save(commit=False)
            answer_sheet.exam = exam
            answer_sheet.student = request.user
            answer_sheet.status = 'processing'

            # Save first to get instance
            answer_sheet.save()

            # Extract text from file safely from uploaded file
            uploaded_file = request.FILES.get('file')
            if uploaded_file:
                answer_sheet.extracted_text = FileProcessor.extract_text_from_uploaded_file(uploaded_file)
                answer_sheet.status = 'evaluated'
                answer_sheet.processed_at = timezone.now()
                answer_sheet.save()

                # Auto-evaluate
                auto_evaluate_answer(answer_sheet)

            messages.success(request, 'Answer sheet submitted successfully!')
            return redirect('exam_detail', pk=exam_pk)
    else:
        form = AnswerSheetForm()

    return render(request, 'student/submit_answer_sheet.html', {
        'form': form,
        'exam': exam
    })


def auto_evaluate_answer(answer_sheet):
    """Automatically evaluate answer sheet"""
    try:
        criteria = get_object_or_404(EvaluationCriteria, exam=answer_sheet.exam)
        
        # Evaluate using the engine with teacher-defined weight
        auto_weight = float(criteria.auto_evaluation_weight or 0.5)
        nlp_weight = 1.0 - auto_weight

        score = EvaluationEngine.evaluate_answer(
            answer_sheet.extracted_text,
            criteria.model_answer,
            criteria.keywords,
            keyword_weight=auto_weight,
            nlp_weight=nlp_weight
        )

        # Convert score to marks
        max_marks = answer_sheet.exam.total_marks
        auto_marks = score * max_marks

        # Create or update result
        result, created = Result.objects.get_or_create(answer_sheet=answer_sheet)
        result.auto_marks = auto_marks
        result.obtained_marks = auto_marks  # Initially set to auto marks
        result.save()

        # Log evaluation
        EvaluationLog.objects.create(
            answer_sheet=answer_sheet,
            evaluation_type='auto',
            result=auto_marks,
            method='combined_nlp_keyword',
            details=json.dumps({
                'score': score,
                'max_marks': max_marks,
                'auto_marks': auto_marks
            })
        )
    except Exception as e:
        print(f"Error in auto-evaluation: {str(e)}")


@login_required
@login_required
def view_answer_sheet(request, pk):
    """View Answer Sheet"""
    answer_sheet = get_object_or_404(AnswerSheet, pk=pk)

    # Check permissions
    if not request.user.is_staff and answer_sheet.student != request.user:
        messages.error(request, 'You are not authorized to view this answer sheet.')
        return redirect('student_dashboard')

    has_result = Result.objects.filter(answer_sheet=answer_sheet).exists()
    context = {
        'answer_sheet': answer_sheet,
        'has_result': has_result,
    }
    return render(request, 'exam/view_answer_sheet.html', context)


# ==================== Evaluation Views ====================

@login_required
def define_evaluation_criteria(request, exam_pk):
    """Define Evaluation Criteria for Exam"""
    exam = get_object_or_404(Exam, pk=exam_pk)

    if exam.teacher != request.user:
        messages.error(request, 'You are not authorized to set criteria for this exam.')
        return redirect('exam_detail', pk=exam_pk)

    criteria, created = EvaluationCriteria.objects.get_or_create(exam=exam)

    if request.method == 'POST':
        form = EvaluationCriteriaForm(request.POST, instance=criteria)
        if form.is_valid():
            form.save()
            messages.success(request, 'Evaluation criteria saved successfully!')
            return redirect('exam_detail', pk=exam_pk)
    else:
        form = EvaluationCriteriaForm(instance=criteria)

    return render(request, 'teacher/define_criteria.html', {
        'form': form,
        'exam': exam
    })


@login_required
def evaluate_answer_sheet(request, answer_sheet_pk):
    """Evaluate Answer Sheet (Teacher Review)"""
    answer_sheet = get_object_or_404(AnswerSheet, pk=answer_sheet_pk)

    if answer_sheet.exam.teacher != request.user:
        messages.error(request, 'You are not authorized to evaluate this answer sheet.')
        return redirect('teacher_dashboard')

    result, created = Result.objects.get_or_create(answer_sheet=answer_sheet)

    if request.method == 'POST':
        form = ResultForm(request.POST, instance=result)
        if form.is_valid():
            result = form.save(commit=False)
            result.evaluated_by = request.user
            result.evaluated_at = timezone.now()

            # Use teacher marks if provided, otherwise keep auto marks
            if result.teacher_marks is not None:
                result.obtained_marks = result.teacher_marks
            
            result.save()

            # Update answer sheet status
            answer_sheet.status = 'reviewed'
            answer_sheet.save()

            # Log evaluation
            EvaluationLog.objects.create(
                answer_sheet=answer_sheet,
                evaluation_type='manual',
                result=result.obtained_marks,
                method='teacher_review',
                details=json.dumps({
                    'teacher': request.user.username,
                    'marks': result.obtained_marks,
                    'feedback': getattr(result, 'teacher_feedback', '')
                })
            )

            # Send feedback email to student if teacher feedback is provided
            if getattr(result, 'teacher_feedback', None):
                student_email = answer_sheet.student.email
                if student_email:
                    subject = f'Feedback for {answer_sheet.exam.title}'
                    message_body = (
                        f'Hello {answer_sheet.student.get_full_name() or answer_sheet.student.username},\n\n'
                        f'Your answer sheet for "{answer_sheet.exam.title}" has been evaluated.\n'
                        f'Marks obtained: {result.obtained_marks}/{answer_sheet.exam.total_marks}\n'
                        f'Grade: {result.grade}\n\n'
                        'Teacher Feedback:\n'
                        f'{result.teacher_feedback}\n\n'
                        'You can review your result in the student dashboard.\n\n'
                        'Best regards,\nSmart Exam Evaluator Team'
                    )
                    try:
                        send_mail(
                            subject,
                            message_body,
                            settings.DEFAULT_FROM_EMAIL,
                            [student_email],
                            fail_silently=False,
                        )
                        messages.success(request, 'Answer sheet evaluated and feedback sent to the student.')
                    except Exception as e:
                        messages.warning(request, f'Answer sheet evaluated, but feedback email could not be sent: {e}')
                else:
                    messages.warning(request, 'Answer sheet evaluated, but student email is not available to send feedback.')
            else:
                messages.success(request, 'Answer sheet evaluated successfully!')

            return redirect('view_result', answer_sheet_pk=answer_sheet.pk)
    else:
        form = ResultForm(instance=result)

    context = {
        'answer_sheet': answer_sheet,
        'result': result,
        'form': form,
    }
    return render(request, 'teacher/evaluate_answer_sheet.html', context)


@login_required
@login_required
def view_result(request, answer_sheet_pk):
    """View Result"""
    answer_sheet = get_object_or_404(AnswerSheet, pk=answer_sheet_pk)

    # Check permissions
    is_teacher = request.user.is_staff and answer_sheet.exam.teacher == request.user
    is_student = not request.user.is_staff and answer_sheet.student == request.user
    
    if not (is_teacher or is_student):
        messages.error(request, 'You are not authorized to view this result.')
        return redirect('student_dashboard' if not request.user.is_staff else 'teacher_dashboard')

    try:
        result = Result.objects.get(answer_sheet=answer_sheet)
    except Result.DoesNotExist:
        messages.error(request, 'Result is not available yet for this answer sheet.')
        return redirect('view_answer_sheet', pk=answer_sheet.pk)

    similarity_details = None
    try:
        criteria = EvaluationCriteria.objects.get(exam=answer_sheet.exam)
        if answer_sheet.extracted_text and criteria.model_answer:
            keyword_score = EvaluationEngine.keyword_matching(
                answer_sheet.extracted_text,
                criteria.keywords
            )
            similarity_score = EvaluationEngine.nlp_similarity(
                answer_sheet.extracted_text,
                criteria.model_answer
            )
            similarity_details = {
                'keyword_score': round(keyword_score * 100, 2),
                'similarity_score': round(similarity_score * 100, 2),
                'auto_weight': round(float(criteria.auto_evaluation_weight or 0.5) * 100, 2),
                'nlp_weight': round((1.0 - float(criteria.auto_evaluation_weight or 0.5)) * 100, 2),
            }
    except EvaluationCriteria.DoesNotExist:
        similarity_details = None

    context = {
        'answer_sheet': answer_sheet,
        'result': result,
        'similarity_details': similarity_details,
    }
    return render(request, 'exam/view_result.html', context)


# ==================== Career Roadmap Views ====================

@login_required
def career_roadmap(request):
    """Student Career Roadmap"""
    if request.user.is_staff:
        return redirect('teacher_dashboard')

    # Get all results for student
    results = Result.objects.filter(answer_sheet__student=request.user)

    if not results.exists():
        context = {'message': 'No exams attempted yet. Take exams to generate your career roadmap.'}
        return render(request, 'student/career_roadmap.html', context)

    # Generate or update roadmap
    roadmap_data = CareerRoadmapGenerator.generate(request.user, results)

    # Build subject score summary for chatbot logic
    subject_summary = {}
    for result in results:
        subject_name = result.answer_sheet.exam.subject.strip()
        subject_data = subject_summary.setdefault(subject_name, {'total': 0, 'count': 0})
        subject_data['total'] += result.percentage
        subject_data['count'] += 1

    subject_scores = [
        {
            'subject': subject,
            'percentage': round(data['total'] / data['count'], 2)
        }
        for subject, data in subject_summary.items()
    ]
    subject_scores.sort(key=lambda item: item['percentage'], reverse=True)
    top_subjects = subject_scores[:5]

    # Store in database
    roadmap, created = CareerRoadmap.objects.get_or_create(student=request.user)
    roadmap.weak_subjects = json.dumps(roadmap_data['weak_subjects'])
    roadmap.strong_subjects = json.dumps(roadmap_data['strong_subjects'])
    roadmap.recommended_courses = json.dumps(roadmap_data['recommendations']['courses'])
    roadmap.recommended_resources = json.dumps(roadmap_data['recommendations']['resources'])
    roadmap.career_suggestions = roadmap_data['career_suggestions']
    roadmap.overall_performance_score = roadmap_data['overall_score']
    roadmap.save()

    recommendation_careers = roadmap_data['recommendations'].get('careers', [])
    if not recommendation_careers:
        recommendation_careers = [
            'Software Engineer',
            'Data Scientist',
            'Frontend Developer',
            'Backend Developer',
            'Security Analyst',
            'Cloud Engineer',
            'Systems Engineer',
        ]

    context = {
        'roadmap': roadmap,
        'weak_subjects': roadmap_data['weak_subjects'],
        'strong_subjects': roadmap_data['strong_subjects'],
        'recommendations': roadmap_data['recommendations'],
        'overall_score': roadmap_data['overall_score'],
        'career_suggestions': roadmap_data['career_suggestions'],
        'top_subjects': top_subjects,
        'avg_percentage': round(CareerRoadmapGenerator.calculate_overall_score(results), 2),
        'subject_scores_json': json.dumps(subject_scores),
        'recommendation_careers_json': json.dumps(recommendation_careers),
    }
    return render(request, 'student/career_roadmap.html', context)


# ==================== Student Results Views ====================

@login_required
def student_results(request):
    """View All Student Results"""
    if request.user.is_staff:
        return redirect('teacher_dashboard')

    results = Result.objects.filter(answer_sheet__student=request.user).order_by('-created_at')

    # Filter by exam subject if provided
    subject_filter = request.GET.get('subject', '')
    if subject_filter:
        results = results.filter(answer_sheet__exam__subject__icontains=subject_filter)

    # Calculate statistics
    total_exams = results.count()
    avg_percentage = results.aggregate(Avg('percentage'))['percentage__avg'] or 0
    best_grade = max([r.grade for r in results], default='N/A')

    context = {
        'results': results,
        'total_exams': total_exams,
        'avg_percentage': round(avg_percentage, 2),
        'best_grade': best_grade,
        'subject_filter': subject_filter,
    }
    return render(request, 'student/results.html', context)


# ==================== Analytics Views ====================

@login_required
def exam_analytics(request, exam_pk):
    """View Exam Analytics (Teacher Only)"""
    exam = get_object_or_404(Exam, pk=exam_pk)

    if exam.teacher != request.user:
        messages.error(request, 'You are not authorized to view analytics for this exam.')
        return redirect('teacher_dashboard')

    answer_sheets = AnswerSheet.objects.filter(exam=exam)
    results = Result.objects.filter(answer_sheet__exam=exam).select_related('answer_sheet__student')

    # Calculate statistics
    total_submissions = answer_sheets.count()
    evaluated_submissions = results.count()
    avg_marks = results.aggregate(Avg('obtained_marks'))['obtained_marks__avg'] or 0
    avg_percentage = results.aggregate(Avg('percentage'))['percentage__avg'] or 0
    highest_score = results.aggregate(Max('obtained_marks'))['obtained_marks__max'] or 0
    lowest_score = results.aggregate(Min('obtained_marks'))['obtained_marks__min'] or 0

    percentages = [result.percentage for result in results]
    if percentages:
        sorted_percentages = sorted(percentages)
        mid = len(sorted_percentages) // 2
        if len(sorted_percentages) % 2:
            median_percentage = sorted_percentages[mid]
        else:
            median_percentage = (sorted_percentages[mid - 1] + sorted_percentages[mid]) / 2
    else:
        median_percentage = 0

    pass_threshold = 50
    pass_count = results.filter(percentage__gte=pass_threshold).count()
    fail_count = evaluated_submissions - pass_count
    pass_rate = (pass_count / evaluated_submissions) * 100 if evaluated_submissions else 0
    fail_rate = 100 - pass_rate if evaluated_submissions else 0

    grade_distribution = {'A': 0, 'B': 0, 'C': 0, 'D': 0, 'F': 0}
    for result in results:
        grade_distribution[result.grade] = grade_distribution.get(result.grade, 0) + 1

    top_students = list(results.order_by('-percentage')[:5])
    bottom_students = list(results.order_by('percentage')[:5])
    student_performance = [
        {
            'student': result.answer_sheet.student.get_full_name() or result.answer_sheet.student.username,
            'marks': round(result.obtained_marks, 2),
            'percentage': round(result.percentage, 2),
            'grade': result.grade,
        }
        for result in results.order_by('-percentage')
    ]

    subject_results = Result.objects.filter(
        answer_sheet__exam__teacher=request.user,
        answer_sheet__exam__subject=exam.subject,
    )
    subject_avg_percentage = subject_results.aggregate(Avg('percentage'))['percentage__avg'] or 0
    subject_total_exams = exam.__class__.objects.filter(teacher=request.user, subject=exam.subject).count()
    subject_grade_distribution = {'A': 0, 'B': 0, 'C': 0, 'D': 0, 'F': 0}
    for result in subject_results:
        subject_grade_distribution[result.grade] = subject_grade_distribution.get(result.grade, 0) + 1

    subject_pass_count = subject_results.filter(percentage__gte=pass_threshold).count()
    subject_total_students = subject_results.count()
    subject_pass_rate = (subject_pass_count / subject_total_students) * 100 if subject_total_students else 0

    context = {
        'exam': exam,
        'total_submissions': total_submissions,
        'evaluated_submissions': evaluated_submissions,
        'avg_marks': round(avg_marks, 2),
        'avg_percentage': round(avg_percentage, 2),
        'highest_score': round(highest_score, 2),
        'lowest_score': round(lowest_score, 2),
        'median_percentage': round(median_percentage, 2),
        'passing_rate': round(pass_rate, 2),
        'failing_rate': round(fail_rate, 2),
        'grade_distribution': json.dumps(grade_distribution),
        'subject_avg_percentage': round(subject_avg_percentage, 2),
        'subject_pass_rate': round(subject_pass_rate, 2),
        'subject_total_exams': subject_total_exams,
        'subject_grade_distribution': json.dumps(subject_grade_distribution),
        'top_students': top_students,
        'bottom_students': bottom_students,
        'student_performance': student_performance,
    }
    return render(request, 'teacher/exam_analytics.html', context)


# ==================== Profile Views ====================

@login_required
def profile(request):
    """User Profile"""
    if request.method == 'POST':
        user_form = UserProfileForm(request.POST, instance=request.user)
        
        if request.user.is_staff:
            profile_form = None
        else:
            student_profile_form = StudentProfileForm(request.POST, instance=request.user.student_profile)
            if student_profile_form.is_valid() and user_form.is_valid():
                user_form.save()
                student_profile_form.save()
                messages.success(request, 'Profile updated successfully!')
                return redirect('profile')
            context = {
                'user_form': user_form,
                'student_profile_form': student_profile_form,
            }
            return render(request, 'profile/profile.html', context)
        
        if user_form.is_valid():
            user_form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('profile')
    else:
        user_form = UserProfileForm(instance=request.user)
        if request.user.is_staff:
            context = {'user_form': user_form}
        else:
            student_profile_form = StudentProfileForm(instance=request.user.student_profile)
            context = {
                'user_form': user_form,
                'student_profile_form': student_profile_form,
            }

    return render(request, 'profile/profile.html', context)
