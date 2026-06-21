"""
Django App Configuration for Smart Exam Evaluator
"""
from django.apps import AppConfig


class ExamappConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'examapp'
    verbose_name = 'Exam Evaluator'

    def ready(self):
        """Initialize app when Django starts"""
        # import examapp.signals  # Import signals if they exist
        pass
