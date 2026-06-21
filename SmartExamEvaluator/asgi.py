"""
Django settings for Asgi on SmartExamEvaluator project.
"""

import os

from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'SmartExamEvaluator.settings')

application = get_asgi_application()
