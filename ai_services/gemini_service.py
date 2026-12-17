import os
import re
import json
import random
from django.conf import settings

VALID_CATEGORIES = [
    'Sanitation & Garbage',
    'Roads & Infrastructure',
    'Water Supply & Sewage',
    'Electricity & Street Lighting',
    'Public Safety & Crime',
    'Public Transport',
    'Healthcare & Hospitals',
    'Education & Schools',
    'General Grievance'
]

def sanitize_pii_regex(text: str) -> str:
    """Regex-based fallback PII scrubber for phone numbers, emails, Aadhaar, etc."""
    if not text:
        return ""
    # Mask Indian mobile numbers (10 digits)
    text = re.sub(r'\b(?:\+91[\s-]?)?[6-9]\d{9}\b', '[REDACTED PHONE NUMBER]', text)
    # Mask emails
    text = re.sub(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', '[REDACTED EMAIL]', text)
    # Mask 12-digit Aadhaar style numbers
    text = re.sub(r'\b\d{4}[\s-]?\d{4}[\s-]?\d{4}\b', '[REDACTED AADHAAR ID]', text)
    return text

def mock_ai_process(description: str, category: str, has_audio: bool = False) -> dict:
    """
    Realistic Mock AI processing engine used when GEMINI_API_KEY is not set or fails.
    """
    clean_desc = sanitize_pii_regex(description)

    # Generate audio transcript
    if has_audio:
        transcript = f"[Audio Transcription System]: 'Respected Authorities, I am submitting a voice report regarding: {clean_desc}. Please take immediate action.'"
    else:
        transcript = f"[Text Intake]: {clean_desc}"

    # Determine summary
    if len(clean_desc) > 80:
        summary = f"Citizen reported an issue concerning {category.lower()}: {clean_desc[:90]}..."
    else:
        summary = f"Reported {category.lower()} issue: {clean_desc}"

    # Validate category
    validated_category = category
    desc_lower = description.lower()

    if any(k in desc_lower for k in ['garbage', 'trash', 'clean', 'waste', 'smell', 'dirt']):
        validated_category = 'Sanitation & Garbage'
    elif any(k in desc_lower for k in ['pothole', 'road', 'bridge', 'pavement', 'traffic signal', 'footpath']):
        validated_category = 'Roads & Infrastructure'
    elif any(k in desc_lower for k in ['water', 'pipe', 'leak', 'drain', 'sewer', 'tap']):
        validated_category = 'Water Supply & Sewage'
    elif any(k in desc_lower for k in ['light', 'dark', 'electric', 'power', 'wire', 'transformer', 'lamp']):
        validated_category = 'Electricity & Street Lighting'
    elif any(k in desc_lower for k in ['theft', 'danger', 'crime', 'hazard', 'police', 'accident', 'harass']):
        validated_category = 'Public Safety & Crime'

    # Determine urgency score (1 - 10)
    urgency_score = 5
    if any(k in desc_lower for k in ['urgent', 'emergency', 'danger', 'hazard', 'overflowing', 'broken wire', 'sparking', 'severe', 'immediately', 'critical']):
        urgency_score = min(10, random.randint(8, 10))
    elif any(k in desc_lower for k in ['pothole', 'dirty', 'delay', 'smell', 'leak']):
        urgency_score = random.randint(6, 8)
    else:
        urgency_score = random.randint(4, 6)

    return {
        'transcript': transcript,
        'pii_removed_description': clean_desc,
        'summary': summary,
        'validated_category': validated_category,
        'urgency_score': urgency_score,
        'ai_engine': 'JanSetu Intelligent Fallback AI (Offline/Mock)'
    }

def process_complaint_with_ai(description: str, category: str, audio_data: str = None) -> dict:
    """
    Main entry point to process complaint using Google Gemini API with seamless Mock fallback.
    """
    gemini_key = getattr(settings, 'GEMINI_API_KEY', '') or os.getenv('GEMINI_API_KEY', '')

    if not gemini_key:
        print("[AI Service] Gemini API key not provided. Utilizing Mock AI engine.")
        return mock_ai_process(description, category, has_audio=bool(audio_data))

    try:
        import google.generativeai as genai
        genai.configure(api_key=gemini_key)
        model = genai.GenerativeModel('gemini-1.5-flash')

        prompt = f"""
        You are JanSetu AI, an expert citizen grievance processing assistant for Indian public portals.
        Analyze the following grievance submission and respond with ONLY a valid JSON object.

        Submitted Category: {category}
        Submitted Description: {description}
        Has Audio Attachment: {'Yes' if audio_data else 'No'}

        Expected JSON format:
        {{
          "transcript": "Transcribed audio content or sanitized text description",
          "pii_removed_description": "Cleaned description with any names, phone numbers, Aadhaar numbers, email addresses, or house numbers replaced with [REDACTED]",
          "summary": "1 to 2 sentence executive summary of the issue",
          "validated_category": "One of: Sanitation & Garbage, Roads & Infrastructure, Water Supply & Sewage, Electricity & Street Lighting, Public Safety & Crime, Public Transport, Healthcare & Hospitals, Education & Schools, General Grievance",
          "urgency_score": <integer from 1 to 10 based on safety hazard, population impact, and emergency severity>
        }}
        """

        response = model.generate_content(prompt)
        text_resp = response.text.strip()

        json_match = re.search(r'\{.*\}', text_resp, re.DOTALL)
        if json_match:
            parsed = json.loads(json_match.group(0))
            parsed['ai_engine'] = 'Google Gemini 1.5 Flash'
            return parsed
        else:
            print("[AI Service Warning] Gemini response not parseable as JSON. Falling back to Mock AI.")
            return mock_ai_process(description, category, has_audio=bool(audio_data))

    except Exception as e:
        print(f"[AI Service Error] Gemini API call failed: {e}. Falling back to Mock AI.")
        return mock_ai_process(description, category, has_audio=bool(audio_data))


def chat_with_ai(message: str, conversation: list = None) -> dict:
    """
    Generic chat helper that returns a short assistant reply.
    Returns: { 'reply': str, 'ai_engine': str }
    Falls back to a lightweight mock reply when Gemini key is unavailable or an error occurs.
    """
    gemini_key = getattr(settings, 'GEMINI_API_KEY', '') or os.getenv('GEMINI_API_KEY', '')

    # Simple mock reply when no key available
    def _mock_reply(msg: str) -> dict:
        lower = msg.lower()
        if any(k in lower for k in ['status', 'track', 'where', 'progress']):
            reply = "You can track a complaint by visiting the 'My Grievance Submissions' section or using the complaint tracking page with your Complaint ID and PIN."
        elif any(k in lower for k in ['how', 'file', 'submit', 'register']):
            reply = "To file a grievance, use the 'Submit New Citizen Grievance' form — provide a description, optional photo/audio, and submit. We'll process it and provide a Complaint ID."
        elif any(k in lower for k in ['help', 'support', 'agent']):
            reply = "I can help summarize issues, suggest categories, and guide you through submission. Ask me about your complaint or how to file one."
        else:
            # generic fallback
            reply = "Thanks for your message. Please provide more details or ask how I can help with your grievance."

        return {'reply': reply, 'ai_engine': 'JanSetu Mock Chat'}

    if not gemini_key:
        return _mock_reply(message)

    try:
        import google.generativeai as genai
        genai.configure(api_key=gemini_key)
        model = genai.GenerativeModel('gemini-1.5')

        convo_text = ''
        if conversation and isinstance(conversation, list):
            convo_text = '\n'.join([f"User: {c}" for c in conversation]) + '\n'

        prompt = f"""
        You are JanSetu Assistant: a concise helpful assistant for citizen grievances.
        Conversation so far:
        {convo_text}

        User: {message}

        Provide a short helpful reply (1-3 sentences) targeted to guide users on filing, tracking, or understanding civic grievances.
        """

        response = model.generate_content(prompt)
        text_resp = response.text.strip()

        return {'reply': text_resp, 'ai_engine': 'Google Gemini Chat'}

    except Exception as e:
        print(f"[AI Service Error] Gemini chat failed: {e}. Using mock reply.")
        return _mock_reply(message)
