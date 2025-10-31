import os
from django.core.wsgi import get_wsgi_application
from django.conf import settings
from django.urls import path
from django.http import JsonResponse
from django.middleware.csrf import get_token
from django.views.decorators.csrf import csrf_exempt
import json

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'medbot_backend.settings')
application = get_wsgi_application()

# Sample data
hospitals = [
    {"id": 1, "name": "City Hospital", "location": "Downtown"},
    {"id": 2, "name": "Greenland Medical Center", "location": "Uptown"}
]

pharmacies = [
    {"id": 1, "name": "MediCare Pharmacy", "location": "Main Street"},
    {"id": 2, "name": "QuickMeds", "location": "Highway Road"}
]

# API Views
def home(request):
    return JsonResponse({"message": "Welcome to MedBot API"})

def get_hospitals(request):
    return JsonResponse(hospitals, safe=False)

def get_pharmacies(request):
    return JsonResponse(pharmacies, safe=False)

@csrf_exempt
@csrf_exempt
def chat(request):
    if request.method == "POST":
        from google import generativeai as genai  # Import inside to avoid startup issues

        # ✅ Configure your Gemini API key
        genai.configure(api_key="YOUR_GEMINI_API_KEY_HERE")

        data = json.loads(request.body)
        user_message = data.get("message", "")

        if not user_message.strip():
            return JsonResponse({"response": "Please enter a message."})

        try:
            # ✅ Use the latest model
            model = genai.GenerativeModel("gemini-2.5-flash")

            # Gemini prompt customization
            prompt = f"""
            You are MedBot, a friendly virtual healthcare assistant.
            The user says: "{user_message}".
            Reply concisely with helpful health information.
            """

            response = model.generate_content(prompt)
            return JsonResponse({"response": response.text})
        except Exception as e:
            print("Gemini error:", e)
            return JsonResponse({"response": "Sorry, I’m having trouble replying right now."})

    return JsonResponse({"error": "Invalid request"}, status=400)

# URL Patterns
urlpatterns = [
    path('', home),
    path('hospitals/', get_hospitals),
    path('pharmacies/', get_pharmacies),
    path('chat/', chat),
]

# Django settings
settings.configure(
    DEBUG=True,
    ROOT_URLCONF=__name__,
    ALLOWED_HOSTS=['*'],
    MIDDLEWARE=['django.middleware.common.CommonMiddleware'],
    INSTALLED_APPS=['corsheaders'],
    CORS_ALLOW_ALL_ORIGINS=True,
)

if __name__ == "__main__":
    from django.core.management import execute_from_command_line
    execute_from_command_line(["manage.py", "runserver", "0.0.0.0:8000"])