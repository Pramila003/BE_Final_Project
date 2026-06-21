# Smart Exam Evaluator - Complete Django Web Application

A comprehensive Django-based web application that automates and assists in evaluating student answer sheets using OCR, NLP, and machine learning techniques.

## 📋 Table of Contents

- [Features](#features)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Installation & Setup](#installation--setup)
- [Database Schema](#database-schema)
- [Usage Guide](#usage-guide)
- [API Endpoints](#api-endpoints)
- [Architecture](#architecture)
- [Future Enhancements](#future-enhancements)

## ✨ Features

### Core Functionality

- **User Authentication**: Secure login/signup with role-based access control
- **Student Dashboard**: Track exams, view results, and access career roadmap
- **Teacher Dashboard**: Create exams, manage question papers, review answer sheets
- **OCR Technology**: Automatic text extraction from images, PDFs, and scanned documents
- **Smart Evaluation**: NLP-based answer evaluation with keyword matching
- **Semi-Automated System**: Teacher validation required for final marks
- **Career Roadmap**: Personalized guidance based on performance analysis

### File Processing

- Support for: JPG, PNG, PDF, DOC, DOCX
- Automatic OCR for scanned documents
- Text extraction from digital PDFs and Word documents
- Safe file handling with validation

### Evaluation Engine

- **Keyword Matching**: Checks for essential keywords in answers
- **NLP Similarity**: TF-IDF based cosine similarity scoring
- **Combined Scoring**: Intelligent fusion of both methods
- **Manual Review**: Teachers can override automated marks
- **Detailed Logging**: Track all evaluation processes

### Career Roadmap System

- Identifies weak and strong areas
- Recommends courses and learning resources
- Suggests suitable career paths
- Provides personalized improvement strategies

## 🛠️ Tech Stack

### Backend

- **Framework**: Django 4.2.7
- **Language**: Python 3.x
- **Database**: SQLite (development), PostgreSQL (production)
- **ORM**: Django ORM

### Frontend

- **Templates**: Django Templates (HTML5)
- **Styling**: Bootstrap 5.3, Custom CSS
- **Interactivity**: JavaScript, jQuery

### Libraries & Tools

- **OCR**: Pytesseract, Tesseract
- **PDF Processing**: PyPDF2, pdf2image
- **Document Processing**: python-docx
- **NLP**: scikit-learn, NLTK
- **Machine Learning**: numpy, pandas
- **File Serving**: Whitenoise
- **Configuration**: python-decouple

## 📁 Project Structure

```
SmartExamEvaluator/
├── SmartExamEvaluator/          # Project configuration
│   ├── settings.py              # Django settings
│   ├── urls.py                  # Main URL routing
│   ├── wsgi.py                  # WSGI application
│   └── asgi.py                  # ASGI application
│
├── examapp/                     # Main application
│   ├── migrations/              # Database migrations
│   ├── static/                  # Static files
│   │   ├── css/
│   │   │   └── style.css        # Main stylesheet
│   │   └── js/
│   │       └── main.js          # Main JavaScript
│   │
│   ├── templates/               # HTML templates
│   │   ├── base.html            # Base template
│   │   ├── home.html            # Home page
│   │   ├── auth/                # Authentication templates
│   │   │   ├── login.html
│   │   │   ├── student_signup.html
│   │   │   └── teacher_signup.html
│   │   ├── student/             # Student pages
│   │   │   ├── dashboard.html
│   │   │   ├── results.html
│   │   │   ├── career_roadmap.html
│   │   │   └── submit_answer_sheet.html
│   │   ├── teacher/             # Teacher pages
│   │   │   ├── dashboard.html
│   │   │   ├── create_exam.html
│   │   │   ├── define_criteria.html
│   │   │   ├── evaluate_answer_sheet.html
│   │   │   ├── exam_analytics.html
│   │   │   └── upload_question_paper.html
│   │   ├── exam/                # Exam pages
│   │   │   ├── exam_detail.html
│   │   │   ├── exam_list.html
│   │   │   ├── view_result.html
│   │   │   ├── view_answer_sheet.html
│   │   │   └── view_question_paper.html
│   │   └── profile/             # Profile page
│   │       └── profile.html
│   │
│   ├── models.py                # Database models
│   ├── views.py                 # View functions
│   ├── forms.py                 # Django forms
│   ├── urls.py                  # App URL routing
│   ├── admin.py                 # Admin configuration
│   ├── utils.py                 # Utility functions (OCR, NLP, etc.)
│   └── apps.py                  # App configuration
│
├── media/                       # User uploaded files
│   └── uploads/
│
├── manage.py                    # Django management script
├── requirements.txt             # Python dependencies
├── .env.example                 # Environment variables template
└── README.md                    # This file
```

## 🚀 Installation & Setup

### Prerequisites

- Python 3.8+
- pip (Python package manager)
- Tesseract OCR (for image text extraction)
- Virtual Environment (recommended)

### Step 1: Clone/Extract Project

```bash
cd SmartExamEvaluator
```

### Step 2: Create Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Tesseract (Required for OCR)

**Windows:**

- Download installer from: https://github.com/UB-Mannheim/tesseract/wiki
- Run installer and note the installation path

**macOS:**

```bash
brew install tesseract
```

**Linux (Ubuntu/Debian):**

```bash
sudo apt-get install tesseract-ocr
```

### Step 4: Install Python Dependencies

```bash
pip install -r requirements.txt
```

### Step 5: Configure Environment Variables

```bash
# Copy example to .env
cp .env.example .env

# Edit .env with your settings
# SECRET_KEY=your-secret-key-here
# DEBUG=True
# TESSERACT_CMD=/path/to/tesseract  # Windows specific
```

### Step 6: Database Setup

```bash
# Create migrations
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Create superuser (admin)
python manage.py createsuperuser
```

### Step 7: Collect Static Files (Optional)

```bash
python manage.py collectstatic
```

### Step 8: Run Development Server

```bash
python manage.py runserver
```

Visit: http://127.0.0.1:8000/

**Admin Panel**: http://127.0.0.1:8000/admin/

## 💾 Database Schema

### Models Overview

#### User (Django Built-in)

- Extends Django's User model
- Fields: username, email, password, first_name, last_name

#### StudentProfile

- **Relationships**: OneToOne with User
- **Fields**:
  - enrollment_number (unique)
  - semester
  - branch
  - phone
  - created_at, updated_at

#### TeacherProfile

- **Relationships**: OneToOne with User
- **Fields**:
  - employee_id (unique)
  - department
  - specialization
  - phone
  - created_at, updated_at

#### Exam

- **Relationships**: ForeignKey to User (teacher)
- **Fields**:
  - title
  - subject
  - description
  - total_marks
  - duration (in minutes)
  - status (draft, published, closed)
  - exam_date
  - created_at, updated_at

#### QuestionPaper

- **Relationships**: OneToOne with Exam
- **Fields**:
  - file (PDF/Image/Document)
  - extracted_text (from OCR)
  - uploaded_at, updated_at

#### AnswerSheet

- **Relationships**:
  - ForeignKey to Exam
  - ForeignKey to User (student)
- **Fields**:
  - file (student's answer)
  - extracted_text (from OCR)
  - status (uploaded, processing, evaluated, reviewed)
  - uploaded_at, processed_at, updated_at

#### EvaluationCriteria

- **Relationships**: OneToOne with Exam
- **Fields**:
  - keywords (comma-separated)
  - model_answer
  - criteria_description
  - auto_evaluation_weight (0-1)
  - created_at, updated_at

#### Result

- **Relationships**: One ToOne with AnswerSheet, ForeignKey to User (teacher)
- **Fields**:
  - obtained_marks
  - auto_marks (from automated evaluation)
  - teacher_marks (manual override)
  - percentage
  - grade (A-F)
  - feedback
  - teacher_feedback
  - evaluated_by, evaluated_at
  - created_at, updated_at

#### CareerRoadmap

- **Relationships**: OneToOne with User (student)
- **Fields**:
  - weak_subjects (JSON)
  - strong_subjects (JSON)
  - recommended_courses (JSON)
  - recommended_resources (JSON)
  - career_suggestions
  - overall_performance_score
  - generated_at, updated_at

#### EvaluationLog

- **Relationships**: ForeignKey to AnswerSheet
- **Fields**:
  - evaluation_type (auto, manual, review)
  - result (marks)
  - method (algorithm used)
  - details (JSON)
  - created_at

## 📖 Usage Guide

### For Students

1. **Sign Up**
   - Go to http://127.0.0.1:8000/
   - Click "Student Signup"
   - Fill enrollment number, semester, branch
   - Create account

2. **View Available Exams**
   - Login to dashboard
   - Click "Exams" in navigation
   - Browse published exams

3. **Submit Answer Sheet**
   - Click on an exam
   - Click "Submit Answer"
   - Upload your answer sheet (PDF, Image, or Doc)
   - System automatically processes and evaluates

4. **View Results**
   - Go to "Results" page
   - Click on specific exam result
   - See marks, grades, and feedback

5. **Career Roadmap**
   - Click "Career Roadmap"
   - View performance analysis
   - See recommendations and career suggestions

### For Teachers

1. **Sign Up**
   - Go to http://127.0.0.1:8000/
   - Click "Teacher Signup"
   - Enter employee ID and department
   - Create account

2. **Create Exam**
   - Go to Dashboard
   - Click "Create Exam"
   - Fill exam details
   - Set status to "Published" when ready

3. **Upload Question Paper**
   - Go to exam detail
   - Click "Upload Questions"
   - Upload question paper (PDF/Image/Doc)
   - System extracts text via OCR if scanned

4. **Define Evaluation Criteria**
   - Go to exam detail
   - Click "Set Criteria"
   - Enter keywords (comma-separated)
   - Provide model answer
   - Set evaluation confidence weight

5. **Evaluate Answers**
   - Go to exam detail
   - View submitted answer sheets
   - Click "Evaluate" on each submission
   - View extracted text
   - Review automated marks
   - Override with teacher marks if needed
   - Add feedback

6. **View Analytics**
   - Go to exam detail
   - Click "Analytics"
   - View grade distribution
   - See performance metrics
   - Export reports if needed

## 🔗 API Endpoints

### Authentication

- `POST /auth/student-signup/` - Student registration
- `POST /auth/teacher-signup/` - Teacher registration
- `POST /auth/login/` - User login
- `POST /auth/logout/` - User logout

### Dashboard

- `GET /student/dashboard/` - Student dashboard
- `GET /teacher/dashboard/` - Teacher dashboard

### Exams

- `GET /exams/` - List all exams
- `GET /exam/<id>/` - Exam details
- `POST /exam/create/` - Create new exam
- `GET /exam/<id>/analytics/` - Exam analytics

### Question Papers

- `POST /exam/<id>/upload-question-paper/` - Upload question paper
- `GET /exam/<id>/view-question-paper/` - View question paper

### Answer Sheets

- `POST /exam/<id>/submit-answer/` - Submit answer sheet
- `GET /answer-sheet/<id>/` - View answer sheet

### Evaluation

- `POST /exam/<id>/define-criteria/` - Define evaluation criteria
- `POST /answer-sheet/<id>/evaluate/` - Evaluate answer sheet
- `GET /answer-sheet/<id>/result/` - View result

### Career

- `GET /student/career-roadmap/` - Career roadmap
- `GET /student/results/` - All results

### Profile

- `GET /profile/` - View/edit profile

## 🏗️ Architecture

### System Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    User (Browser)                        │
└────────────────────────┬────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────┐
│              Django Web Server                           │
│  ┌──────────────────────────────────────────────────┐  │
│  │           URL Routing (urls.py)                  │  │
│  └────────────────────────┬─────────────────────────┘  │
│  ┌────────────────────────▼─────────────────────────┐  │
│  │      Views (views.py) - Business Logic            │  │
│  │  ┌──────────────────────────────────────────┐   │  │
│  │  │ - Authentication Views                   │   │  │
│  │  │ - Dashboard Views                        │   │  │
│  │  │ - Exam Management Views                  │   │  │
│  │  │ - Evaluation Views                       │   │  │
│  │  │ - Career Roadmap Views                   │   │  │
│  │  └──────────────────────────────────────────┘   │  │
│  └────────────────────────┬─────────────────────────┘  │
│  ┌────────────────────────▼─────────────────────────┐  │
│  │    Utilities (utils.py)                           │  │
│  │  ┌──────────────────────────────────────────┐   │  │
│  │  │ FileProcessor (OCR, text extraction)     │   │  │
│  │  │ TextProcessor (cleaning, tokenization)   │   │  │
│  │  │ EvaluationEngine (NLP, keyword matching) │   │  │
│  │  │ CareerRoadmapGenerator (analysis)        │   │  │
│  │  └──────────────────────────────────────────┘   │  │
│  └────────────────────────┬─────────────────────────┘  │
│  ┌────────────────────────▼─────────────────────────┐  │
│  │    Forms (forms.py) - Data Validation            │  │
│  └────────────────────────┬─────────────────────────┘  │
│  ┌────────────────────────▼─────────────────────────┐  │
│  │    Models (models.py) - Data Schema              │  │
│  └────────────────────────┬─────────────────────────┘  │
│                           │                             │
└───────────────────────────┼─────────────────────────────┘
                            │
┌───────────────────────────▼─────────────────────────────┐
│              Database (SQLite/PostgreSQL)               │
│  ┌──────────────────────────────────────────────────┐  │
│  │ - User Data                                      │  │
│  │ - Exams & Questions                             │  │
│  │ - Answer Sheets                                 │  │
│  │ - Results & Evaluations                         │  │
│  │ - Career Roadmaps                               │  │
│  │ - Evaluation Logs                               │  │
│  └──────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────┘

```

### Evaluation Flow

```
1. Student Uploads Answer
        ↓
2. FileProcessor.extract_text()
   - Detects file type
   - Applies OCR if needed
   - Returns clean text
        ↓
3. EvaluationEngine.evaluate_answer()
   ├─ Keyword Matching (40% weight)
   │  └─ Checks for essential keywords
   │
   ├─ NLP Similarity (60% weight)
   │  ├─ TF-IDF Vectorization
   │  ├─ Cosine Similarity Calculation
   │  └─ Returns similarity score (0-1)
   │
   └─ Combined Score = (keyword_score * 0.4) + (nlp_score * 0.6)
        ↓
4. Auto Marks = Combined Score × Total Marks
        ↓
5. Teacher Review
   ├─ Can accept auto marks
   └─ Can override with manual marks
        ↓
6. Final Marks Stored
        ↓
7. Grade Calculated
   A: 90-100%, B: 80-89%, C: 70-79%, D: 60-69%, F: <60%
        ↓
8. Logged for Analytics
```

### Career Roadmap Logic

```
1. Aggregate all results for student
        ↓
2. Identify Weak Areas (avg % < 70%)
        ↓
3. Identify Strong Areas (avg % ≥ 80%)
        ↓
4. Map subjects to skills
        ↓
5. Generate recommendations
   - Courses
   - Resources
   - Career paths
        ↓
6. Overall performance score
        ↓
7. Career suggestions based on:
   - Overall score
   - Weak areas
   - Strong areas
        ↓
8. Store in database with timestamp
```

## 🔐 Security Features

- CSRF protection on all forms
- SQL injection prevention via ORM
- Password hashing with Django's system
- Role-based access control
- Secure file upload validation
- Environment-based secrets management

## 🚀 Deployment

### Production Settings

1. **Update settings.py:**

   ```python
   DEBUG = False
   ALLOWED_HOSTS = ['yourdomain.com', 'www.yourdomain.com']
   SECRET_KEY = 'your-secret-key'
   ```

2. **Use PostgreSQL:**

   ```python
   DATABASES = {
       'default': {
           'ENGINE': 'django.db.backends.postgresql',
           'NAME': 'your_db_name',
           'USER': 'your_db_user',
           'PASSWORD': 'your_db_password',
           'HOST': 'localhost',
           'PORT': '5432',
       }
   }
   ```

3. **Run migrations:**

   ```bash
   python manage.py migrate --settings=SmartExamEvaluator.settings.production
   ```

4. **Collect static files:**

   ```bash
   python manage.py collectstatic --noinput
   ```

5. **Use Gunicorn:**
   ```bash
   gunicorn SmartExamEvaluator.wsgi:application --bind 0.0.0.0:8000
   ```

## 📊 Key Statistics

- **Total Models**: 8
- **Total Views**: 25+
- **Templates**: 20+
- **URLs**: 20+
- **Database Tables**: 10+
- **Lines of Code**: 3000+

## 🔮 Future Enhancements

1. **Advanced Features**
   - Multiple choice question support
   - Video answer submissions
   - Real-time collaborative evaluation
   - Anonymous evaluation mode
   - Plagiarism detection

2. **AI/ML Improvements**
   - Deep learning models for writing assessment
   - Semantic understanding beyond keywords
   - Handwriting recognition improvements
   - Contextual grading

3. **User Experience**
   - Mobile app (iOS/Android)
   - Dark mode
   - Multi-language support
   - Email notifications
   - SMS alerts

4. **Integration**
   - LMS integration (Canvas, Blackboard)
   - Video conferencing integration
   - Cloud storage integration (AWS S3, Google Drive)
   - Payment gateway for premium features

5. **Analytics & Reporting**
   - Advanced dashboards
   - Predictive analytics
   - SWOT analysis per student
   - Comparative performance reports
   - Data export (PDF, Excel)

6. **Administrative**
   - Bulk user import
   - Batch exam creation
   - Automated result generation
   - Exam templates
   - API for third-party integration

## 📞 Support & Maintenance

For issues and questions:

1. Check Django documentation: https://docs.djangoproject.com/
2. Review Tesseract docs: https://github.com/UB-Mannheim/tesseract/wiki
3. Scikit-learn guide: https://scikit-learn.org/stable/documentation.html
4. NLTK documentation: https://www.nltk.org/

## 📄 License

This project is provided as-is for educational purposes.

---

**Created**: 2024
**Version**: 1.0
**Status**: Production Ready

**For Project Presentation:**

- This system is suitable for college project submission
- Visit viva explanation with complete documentation
- Resume discussion with architecture diagrams
- Interview preparation with feature demonstrations

Happy Evaluating! 🎓
