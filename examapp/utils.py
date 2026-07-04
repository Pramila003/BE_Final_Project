"""
Utility Functions for Smart Exam Evaluator
File Processing, OCR, and Evaluation Logic
"""

import os
import json
import tempfile
import pytesseract
from pathlib import Path
from pdf2image import convert_from_path
from docx import Document
from pypdf import PdfReader
import difflib
import nltk
from django.conf import settings

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')

from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize


class FileProcessor:
    """Handle file processing and text extraction"""

    ALLOWED_EXTENSIONS = {'jpg', 'jpeg', 'png', 'pdf', 'doc', 'docx'}

    @staticmethod
    def get_file_extension(file_path):
        """Get file extension"""
        return Path(file_path).suffix.lower().lstrip('.')

    @staticmethod
    def is_valid_file(file_path):
        """Check if file type is allowed"""
        ext = FileProcessor.get_file_extension(file_path)
        return ext in FileProcessor.ALLOWED_EXTENSIONS

    @staticmethod
    def extract_text_from_image(image_path):
        """Extract text from image using OCR"""
        try:
            text = pytesseract.image_to_string(image_path)
            return text.strip()
        except Exception as e:
            return f"Error extracting text from image: {str(e)}"

    @staticmethod
    def _preprocess_pil_image(image):
        """Apply preprocessing to a PIL Image to improve OCR accuracy."""
        try:
            # Ensure RGB then convert to grayscale
            image = image.convert('L')

            # Autocontrast and increase contrast
            image = ImageOps.autocontrast(image)
            enhancer = ImageEnhance.Contrast(image)
            image = enhancer.enhance(1.4)

            # Median filter to reduce noise
            image = image.filter(ImageFilter.MedianFilter(size=3))

            # Upscale small images to improve OCR
            w, h = image.size
            if w < 1000:
                new_w = 1000
                new_h = int(h * (new_w / max(w, 1)))
                image = image.resize((new_w, new_h), Image.LANCZOS)

            # Simple binary threshold to improve text isolation
            image = image.point(lambda p: 0 if p < 140 else 255, '1')

            return image
        except Exception:
            return image

    @staticmethod
    def extract_text_from_pdf(pdf_path):
        """Extract text from PDF (both scanned and text-based)"""
        text = ""
        try:
            # First try text-based extraction
            with open(pdf_path, 'rb') as file:
                pdf_reader = PdfReader(file)
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"

            # If no text extracted, use OCR
            if len(text.strip()) < 50:  # If very little text, probably scanned
                images = convert_from_path(pdf_path)
                for image in images:
                    pre = FileProcessor._preprocess_pil_image(image)
                    text += FileProcessor._ocr_from_pil(pre) + "\n"

            return text.strip()
        except Exception as e:
            return f"Error extracting text from PDF: {str(e)}"

    @staticmethod
    def extract_text_from_word(doc_path):
        """Extract text from .doc/.docx files"""
        try:
            doc = Document(doc_path)
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            return text.strip()
        except Exception as e:
            return f"Error extracting text from Word document: {str(e)}"

    @staticmethod
    def extract_text(file_path):
        """Main method to extract text based on file type"""
        if not FileProcessor.is_valid_file(file_path):
            return "File type not supported"

        ext = FileProcessor.get_file_extension(file_path)

        if ext in {'jpg', 'jpeg', 'png'}:
            return FileProcessor.extract_text_from_image(file_path)
        elif ext == 'pdf':
            return FileProcessor.extract_text_from_pdf(file_path)
        elif ext in {'doc', 'docx'}:
            return FileProcessor.extract_text_from_word(file_path)
        else:
            return "Unsupported file type"

    @staticmethod
    def extract_text_from_uploaded_file(uploaded_file):
        """Save an uploaded file temporarily and extract its text."""
        filename = uploaded_file.name
        ext = FileProcessor.get_file_extension(filename)
        if ext not in FileProcessor.ALLOWED_EXTENSIONS:
            return "File type not supported"

        with tempfile.NamedTemporaryFile(delete=False, suffix=f'.{ext}') as tmp_file:
            for chunk in uploaded_file.chunks():
                tmp_file.write(chunk)
            temp_path = tmp_file.name

        try:
            return FileProcessor.extract_text(temp_path)
        finally:
            try:
                os.remove(temp_path)
            except OSError:
                pass


class TextProcessor:
    """Process and clean text"""

    @staticmethod
    def clean_text(text):
        """Clean and preprocess text"""
        if not text:
            return ""

        # Convert to lowercase
        text = text.lower()

        # Remove extra whitespace
        text = ' '.join(text.split())

        return text

    @staticmethod
    def tokenize(text):
        """Tokenize text"""
        return word_tokenize(text)

    @staticmethod
    def remove_stopwords(tokens):
        """Remove common stopwords"""
        stop_words = set(stopwords.words('english'))
        return [token for token in tokens if token.isalnum() and token not in stop_words]


class EvaluationEngine:
    """Core evaluation logic using NLP and keyword matching"""

    @staticmethod
    def keyword_matching(student_answer, keywords):
        """
        Keyword-based evaluation
        Returns score between 0 and 1
        """
        if not keywords or not student_answer:
            return 0

        keywords_list = [kw.strip().lower() for kw in keywords.split(',')]
        student_answer_lower = student_answer.lower()

        found_keywords = sum(1 for kw in keywords_list if kw in student_answer_lower)
        total_keywords = len(keywords_list)

        if total_keywords == 0:
            return 0

        score = found_keywords / total_keywords
        return min(score, 1.0)

    @staticmethod
    def nlp_similarity(student_answer, model_answer):
        """
        NLP-based similarity using difflib
        Returns score between 0 and 1
        """
        if not student_answer or not model_answer:
            return 0

        try:
            # Clean texts
            student_clean = TextProcessor.clean_text(student_answer)
            model_clean = TextProcessor.clean_text(model_answer)

            if not student_clean or not model_clean:
                return 0

            # Calculate similarity using difflib
            similarity = difflib.SequenceMatcher(None, student_clean, model_clean).ratio()
            return float(similarity)

        except Exception as e:
            print(f"Error in NLP similarity: {str(e)}")
            return 0

    @staticmethod
    def evaluate_answer(student_answer, model_answer, keywords, keyword_weight=0.4, nlp_weight=0.6):
        """
        Combined evaluation using both keyword matching and NLP similarity
        
        Args:
            student_answer: Student's answer text
            model_answer: Expected/model answer
            keywords: Comma-separated keywords
            keyword_weight: Weight for keyword matching (0-1)
            nlp_weight: Weight for NLP similarity (0-1)
        
        Returns:
            Score between 0 and 1
        """
        keyword_score = EvaluationEngine.keyword_matching(student_answer, keywords)
        nlp_score = EvaluationEngine.nlp_similarity(student_answer, model_answer)

        # Combine scores
        combined_score = (keyword_score * keyword_weight) + (nlp_score * nlp_weight)
        combined_score = combined_score / (keyword_weight + nlp_weight)

        # Penalize highly partial submissions by scaling with answer length proportion.
        # This makes the score reflect how much of the expected answer is actually present.
        student_clean = TextProcessor.clean_text(student_answer)
        model_clean = TextProcessor.clean_text(model_answer)
        if model_clean:
            length_ratio = min(len(student_clean) / max(len(model_clean), 1), 1.0)
            combined_score *= length_ratio

        return min(combined_score, 1.0)


class CareerRoadmapGenerator:
    """Generate career roadmap based on student performance"""

    # Define skill mapping and recommendations
    SKILL_RECOMMENDATIONS = {
        'programming': {
            'courses': ['Python Mastery', 'Advanced Data Structures', 'Competitive Programming'],
            'resources': ['LeetCode', 'GeeksforGeeks', 'HackerRank', 'Codeforces'],
            'careers': ['Software Engineer', 'Full Stack Developer', 'Systems Engineer']
        },
        'database': {
            'courses': ['Database Design', 'SQL Mastery', 'NoSQL Technologies'],
            'resources': ['SQLZoo', 'Khan Academy - Databases', 'Mode Analytics SQL Tutorial'],
            'careers': ['Database Administrator', 'Data Engineer', 'Backend Developer']
        },
        'web_development': {
            'courses': ['Web Development Bootcamp', 'React Advanced', 'Vue.js Fundamentals'],
            'resources': ['MDN Web Docs', 'FreeCodeCamp', 'Udemy - Web Dev'],
            'careers': ['Frontend Developer', 'Full Stack Developer', 'Web Designer']
        },
        'data_science': {
            'courses': ['Machine Learning', 'Deep Learning', 'Statistical Analysis'],
            'resources': ['Coursera ML', 'Kaggle', 'Fast.ai', 'Towards Data Science'],
            'careers': ['Data Scientist', 'ML Engineer', 'Research Scientist']
        },
        'cyber_security': {
            'courses': ['Ethical Hacking', 'Network Security', 'Penetration Testing'],
            'resources': ['TryHackMe', 'HackTheBox', 'OWASP Resources'],
            'careers': ['Security Analyst', 'Penetration Tester', 'Security Architect']
        }
    }

    SUBJECT_SKILLS_MAPPING = {
        'programming': ['programming', 'web_development'],
        'database': ['database', 'data_science'],
        'web': ['web_development', 'programming'],
        'security': ['cyber_security'],
        'ml': ['data_science'],
        'math': ['data_science'],
    }

    @staticmethod
    def get_weak_areas(results_queryset):
        """Identify weak areas from exam results"""
        weak_areas = {}
        
        for result in results_queryset:
            exam = result.answer_sheet.exam
            subject = exam.subject.lower()
            percentage = result.percentage

            if subject not in weak_areas:
                weak_areas[subject] = {'percentage': percentage, 'count': 1}
            else:
                weak_areas[subject]['percentage'] += percentage
                weak_areas[subject]['count'] += 1

        # Calculate averages and filter weak areas (< 70%)
        weak_subjects = {}
        for subject, data in weak_areas.items():
            avg_percentage = data['percentage'] / data['count']
            if avg_percentage < 70:
                weak_subjects[subject] = round(avg_percentage, 2)

        return weak_subjects

    @staticmethod
    def get_strong_areas(results_queryset):
        """Identify strong areas from exam results"""
        strong_areas = {}
        
        for result in results_queryset:
            exam = result.answer_sheet.exam
            subject = exam.subject.lower()
            percentage = result.percentage

            if subject not in strong_areas:
                strong_areas[subject] = {'percentage': percentage, 'count': 1}
            else:
                strong_areas[subject]['percentage'] += percentage
                strong_areas[subject]['count'] += 1

        # Calculate averages and filter strong areas (>= 80%)
        strong_subjects = {}
        for subject, data in strong_areas.items():
            avg_percentage = data['percentage'] / data['count']
            if avg_percentage >= 80:
                strong_subjects[subject] = round(avg_percentage, 2)

        return strong_subjects

    @staticmethod
    def generate_recommendations(weak_areas, strong_areas):
        """Generate course and resource recommendations"""
        recommendations = {
            'courses': [],
            'resources': [],
            'careers': []
        }

        # Get recommended skills based on weak areas
        recommended_skills = set()
        for subject in weak_areas.keys():
            subject_lower = subject.lower()
            if subject_lower in CareerRoadmapGenerator.SUBJECT_SKILLS_MAPPING:
                recommended_skills.update(
                    CareerRoadmapGenerator.SUBJECT_SKILLS_MAPPING[subject_lower]
                )

        # Collect recommendations from each skill
        for skill in recommended_skills:
            if skill in CareerRoadmapGenerator.SKILL_RECOMMENDATIONS:
                skill_rec = CareerRoadmapGenerator.SKILL_RECOMMENDATIONS[skill]
                recommendations['courses'].extend(skill_rec['courses'])
                recommendations['resources'].extend(skill_rec['resources'])
                recommendations['careers'].extend(skill_rec['careers'])

        # Remove duplicates
        recommendations['courses'] = list(set(recommendations['courses']))
        recommendations['resources'] = list(set(recommendations['resources']))
        recommendations['careers'] = list(set(recommendations['careers']))

        return recommendations

    @staticmethod
    def generate_career_suggestions(weak_areas, strong_areas, overall_score):
        """Generate personalized career suggestions"""
        if overall_score >= 85:
            return "Excellent performance! You're well-suited for senior developer or architect roles."
        elif overall_score >= 75:
            return "Good performance! Consider specializing in one area: Full Stack Development or Data Science."
        elif overall_score >= 60:
            return "Average performance. Focus on strengthening fundamental concepts and practice consistently."
        else:
            return "Need improvement. Review basics and consider tutoring. Focus on one subject at a time."

    @staticmethod
    def calculate_overall_score(results_queryset):
        """Calculate overall performance score"""
        if not results_queryset.exists():
            return 0

        total_percentage = sum(result.percentage for result in results_queryset)
        avg_percentage = total_percentage / results_queryset.count()
        return round(avg_percentage, 2)

    @staticmethod
    def generate(student_user, results_queryset):
        """Main method to generate complete career roadmap"""
        weak_areas = CareerRoadmapGenerator.get_weak_areas(results_queryset)
        strong_areas = CareerRoadmapGenerator.get_strong_areas(results_queryset)
        recommendations = CareerRoadmapGenerator.generate_recommendations(weak_areas, strong_areas)
        overall_score = CareerRoadmapGenerator.calculate_overall_score(results_queryset)
        career_suggestions = CareerRoadmapGenerator.generate_career_suggestions(
            weak_areas, strong_areas, overall_score
        )

        return {
            'weak_subjects': weak_areas,
            'strong_subjects': strong_areas,
            'recommendations': recommendations,
            'overall_score': overall_score,
            'career_suggestions': career_suggestions
        }
