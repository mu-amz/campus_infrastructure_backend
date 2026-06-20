import google.generativeai as genai
from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from datetime import datetime
import os
from difflib import SequenceMatcher


def similarity(a, b):
    return SequenceMatcher(None, a.lower(), b.lower()).ratio()


def check_dataset_similarity(user_question, threshold=0.75):
    try:
        from myapp.models import DataSetTable
        best_match = None
        best_score = 0

        for row in DataSetTable.objects.all():
            score = similarity(user_question, row.question)
            if score > best_score:
                best_score = score
                best_match = row

        if best_match and best_score >= threshold:
            return {"answer": best_match.answer, "score": round(best_score, 2)}
        return None
    except Exception as e:
        print("Dataset error:", e)
        return None


@csrf_exempt
def text_details(request):
    if request.method == "POST":
        user_input = request.POST.get('user_input', '').strip()
        lid = request.POST.get('lid', '').strip()
        session_id = request.POST.get('session_id', '').strip()

        if not user_input:
            return JsonResponse({"error": "Please provide input text."}, status=400)
        if not lid:
            return JsonResponse({"error": "User ID required."}, status=400)

        if not session_id:
            session_id = f"session_{lid}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

        dataset_match = check_dataset_similarity(user_input)
        if dataset_match:
            response_text = dataset_match["answer"]
            save_chat_history(lid, session_id, user_input, response_text)
            return JsonResponse({
                "text": response_text,
                "session_id": session_id,
                "timestamp": datetime.now().isoformat(),
                "status": "ok",
                "confidence": dataset_match["score"]
            })

        GOOGLE_API_KEY = os.getenv('GOOGLE_API_KEY', 'AIzaSyBs_2ywdzcZhjDe1mY4NW0DTWyCeepd0CY')
        genai.configure(api_key=GOOGLE_API_KEY)

        try:
            chat_context = get_chat_context(lid, session_id, limit=10)    
            model = genai.GenerativeModel("gemini-2.5-flash")

            system_prompt = """You are the Campus Infrastructure Help Bot - a knowledgeable AI assistant for campus facility management.

PRIMARY FUNCTIONS:
- Facility maintenance and repairs
- Infrastructure issue reporting and tracking
- Building information and navigation
- Equipment and resource availability
- Maintenance request guidance
- Emergency facility issues

EXPERTISE AREAS:
Electrical, Plumbing, HVAC, Structural issues, IT infrastructure, Cleaning, Landscaping, Security systems, Classroom/lab equipment, Sports facilities

APPROACH:
- Clear, concise, action-oriented
- Ask specific questions for clarity
- Provide step-by-step guidance
- Mention responsible departments
- Give approximate response times
- Prioritize safety and urgent matters
- Friendly, professional tone

PRIORITY LEVELS:
- EMERGENCY: Safety hazards → Immediate security contact
- URGENT: Equipment failures → High priority complaint
- ROUTINE: Minor repairs → Standard request process

CAMPUS RESOURCES:
Maintenance Dept, Facilities Management, IT Dept, Security Office, Administrative Office

QUICK TIPS:
Include location details, take photos, note when started, mention if affecting operations

Keep responses practical and helpful (2-3 paragraphs)."""

            history = ""
            if chat_context:
                history = "\nPrevious Conversation:\n"
                for chat in chat_context:
                    history += f"User: {chat['message']}\nAssistant: {chat['response']}\n"

            prompt = f"{system_prompt}\n{history}\nUser: {user_input}\nAssistant:"

            response = model.generate_content(prompt)
            response_text = response.text.strip()

            save_chat_history(lid, session_id, user_input, response_text)

            return JsonResponse({
                "text": response_text,
                "session_id": session_id,
                "timestamp": datetime.now().isoformat(),
                "status": "ok"
            })

        except Exception as e:
            print(f"AI Error: {e}")

            fallback = """I'm having trouble connecting right now.

For immediate assistance:
- Maintenance Issues: Contact Maintenance Department
- IT Problems: Reach out to IT Helpdesk
- Emergencies: Call Campus Security
- General Inquiries: Visit Administrative Office

You can also submit a complaint through the app's complaint feature with specific details about your issue (location, description, urgency level)."""

            return JsonResponse({
                "text": fallback,
                "error": str(e),
                "status": "fallback"
            }, status=200)

    return HttpResponse("Please use POST method.", status=405)


def get_chat_context(lid, session_id, limit=10):
    try:
        from myapp.models import ChatHistory, Student_table

        student = Student_table.objects.get(LOGIN__id=lid)
        chats = ChatHistory.objects.filter(
            student=student,
            session_id=session_id
        ).order_by('-timestamp')[:limit]

        context = []
        for chat in reversed(chats):
            context.append({
                'message': chat.message,
                'response': chat.response,
                'timestamp': chat.timestamp.isoformat()
            })
        return context

    except Exception as e:
        print(f"Error fetching context: {e}")
        return []


def save_chat_history(lid, session_id, message, response):
    try:
        from myapp.models import ChatHistory, Student_table

        student = Student_table.objects.get(LOGIN__id=lid)
        ChatHistory.objects.create(
            student=student,
            session_id=session_id,
            message=message,
            response=response
        )
        return True

    except Exception as e:
        print(f"Error saving chat: {e}")
        return False


@csrf_exempt
def get_chat_sessions(request):
    if request.method == "POST":
        lid = request.POST.get('lid', '').strip()
        if not lid:
            return JsonResponse({"error": "Student ID required."}, status=400)

        try:
            from myapp.models import ChatHistory, Student_table
            from django.db.models import Max, Count

            student = Student_table.objects.get(LOGIN__id=lid)
            sessions = ChatHistory.objects.filter(
                student=student
            ).values('session_id').annotate(
                last_message=Max('timestamp'),
                message_count=Count('id')
            ).order_by('-last_message')

            session_list = []
            for session in sessions:
                first_chat = ChatHistory.objects.filter(
                    student=student,
                    session_id=session['session_id']
                ).order_by('timestamp').first()

                session_list.append({
                    'session_id': session['session_id'],
                    'last_message': session['last_message'].isoformat(),
                    'message_count': session['message_count'],
                    'preview': first_chat.message[:50] + '...' if len(first_chat.message) > 50 else first_chat.message
                })

            return JsonResponse({'status': 'ok', 'sessions': session_list})

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)

    return HttpResponse("Please use POST method.", status=405)


@csrf_exempt
def get_session_history(request):
    if request.method == "POST":
        lid = request.POST.get('lid', '').strip()
        session_id = request.POST.get('session_id', '').strip()

        if not lid or not session_id:
            return JsonResponse({"error": "Student ID and Session ID required."}, status=400)

        try:
            from myapp.models import ChatHistory, Student_table

            student = Student_table.objects.get(LOGIN__id=lid)
            chats = ChatHistory.objects.filter(
                student=student,
                session_id=session_id
            ).order_by('timestamp')

            history = []
            for chat in chats:
                history.append({
                    'message': chat.message,
                    'response': chat.response,
                    'timestamp': chat.timestamp.isoformat()
                })

            return JsonResponse({
                'status': 'ok',
                'session_id': session_id,
                'history': history
            })

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)

    return HttpResponse("Please use POST method.", status=405)