import datetime
import hashlib
import random
import uuid
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from database import get_collection
from authentication.utils import jwt_required
from ai_services.gemini_service import process_complaint_with_ai, chat_with_ai

def generate_complaint_id():
    year = datetime.datetime.now().year
    rand_num = random.randint(1000, 9999)
    return f"JS-{year}-{rand_num}"

def generate_6digit_pin():
    return f"{random.randint(100000, 999999)}"

def compute_sha256_hash(data_str: str) -> str:
    return hashlib.sha256(data_str.encode('utf-8')).hexdigest()

@api_view(['POST'])
@jwt_required(allowed_roles=['citizen'])
def submit_complaint(request):
    """
    Citizen submits a complaint with category, description, audio, photo evidence, and location.
    Triggers Gemini/Mock AI processing, generates Complaint ID, 6-digit PIN, and SHA-256 hash.
    """
    payload = request.user_payload
    citizen_id = payload.get('user_id')

    data = request.data
    category = data.get('category', 'General Grievance').strip()
    description = data.get('description', '').strip()
    audio = data.get('audio', '')
    photo_evidence = data.get('photo_evidence', '')
    latitude = data.get('latitude', None)
    longitude = data.get('longitude', None)
    address = data.get('address', 'Location captured via GPS').strip()

    if not description and not audio:
        return Response(
            {'error': 'Please provide either a text description or record audio for your grievance.'},
            status=status.HTTP_400_BAD_REQUEST
        )

    # Trigger AI processing
    ai_result = process_complaint_with_ai(
        description=description or "Audio grievance submission",
        category=category,
        audio_data=audio
    )

    complaint_id = generate_complaint_id()
    complaint_pin = generate_6digit_pin()
    created_at = datetime.datetime.now(datetime.timezone.utc).isoformat()

    # Calculate cryptographic SHA-256 integrity hash
    raw_hash_input = f"{complaint_id}|{citizen_id}|{ai_result.get('pii_removed_description')}|{created_at}|{complaint_pin}"
    sha256_hash = compute_sha256_hash(raw_hash_input)

    complaint_doc = {
        '_id': complaint_id,
        'complaint_id': complaint_id,
        'citizen_id': citizen_id,
        'citizen_name': payload.get('full_name', 'Citizen'),
        'citizen_email': payload.get('email', ''),
        'category': ai_result.get('validated_category', category),
        'original_category': category,
        'description': ai_result.get('pii_removed_description', description),
        'original_description': description,
        'audio': audio,
        'transcript': ai_result.get('transcript', ''),
        'summary': ai_result.get('summary', ''),
        'urgency_score': ai_result.get('urgency_score', 5),
        'photo_evidence': photo_evidence,
        'latitude': latitude,
        'longitude': longitude,
        'address': address,
        'status': 'Pending Validation',
        'validator_remarks': '',
        'official_remarks': '',
        'complaint_pin': complaint_pin,
        'sha256_hash': sha256_hash,
        'ai_engine': ai_result.get('ai_engine', 'AI Engine'),
        'created_at': created_at,
        'updated_at': created_at
    }

    complaints_col = get_collection('complaints')
    complaints_col.insert_one(complaint_doc)

    return Response({
        'message': 'Complaint registered successfully and processed by JanSetu AI.',
        'complaint': complaint_doc
    }, status=status.HTTP_201_CREATED)


@api_view(['POST'])
def chatbot(request):
    """Simple chatbot endpoint for complaint guidance and queries.
    Expects JSON: { message: str, conversation?: [str] }
    """
    message = (request.data.get('message') or '').strip()
    conversation = request.data.get('conversation', None)

    if not message:
        return Response({'error': 'Message is required.'}, status=status.HTTP_400_BAD_REQUEST)

    ai_resp = chat_with_ai(message, conversation=conversation)

    return Response({
        'reply': ai_resp.get('reply'),
        'ai_engine': ai_resp.get('ai_engine', 'AI Engine')
    }, status=status.HTTP_200_OK)


@api_view(['GET'])
@jwt_required(allowed_roles=['citizen'])
def my_complaints(request):
    """List complaints submitted by the logged in citizen."""
    payload = request.user_payload
    citizen_id = payload.get('user_id')

    complaints_col = get_collection('complaints')
    docs = complaints_col.find({'citizen_id': citizen_id}, sort_field='created_at', reverse=True)

    return Response({'complaints': docs}, status=status.HTTP_200_OK)


@api_view(['GET'])
def track_complaint(request):
    """Public complaint tracking by Complaint ID and PIN/hash."""
    cid = request.query_params.get('id', '').strip()
    pin = request.query_params.get('pin', '').strip()

    if not cid:
        return Response({'error': 'Complaint ID is required for tracking.'}, status=status.HTTP_400_BAD_REQUEST)

    complaints_col = get_collection('complaints')
    doc = complaints_col.find_one({'complaint_id': cid})

    if not doc:
        doc = complaints_col.find_one({'_id': cid})

    if not doc:
        return Response({'error': 'Complaint not found.'}, status=status.HTTP_404_NOT_FOUND)

    if pin and doc.get('complaint_pin') != pin:
        return Response({'error': 'Invalid Complaint PIN for this Grievance ID.'}, status=status.HTTP_401_UNAUTHORIZED)

    return Response({'complaint': doc}, status=status.HTTP_200_OK)


@api_view(['GET'])
@jwt_required(allowed_roles=['validator'])
def pending_complaints(request):
    """Validator queue: retrieve all complaints in 'Pending Validation' status."""
    complaints_col = get_collection('complaints')
    docs = complaints_col.find({'status': 'Pending Validation'}, sort_field='created_at', reverse=True)
    return Response({'complaints': docs}, status=status.HTTP_200_OK)


@api_view(['POST'])
@jwt_required(allowed_roles=['validator'])
def validate_complaint(request, complaint_id):
    """Validator review: Verify or Reject a pending complaint."""
    payload = request.user_payload
    action = request.data.get('action', '').lower()
    remarks = request.data.get('validator_remarks', '').strip()

    if action not in ['verify', 'reject', 'verified', 'rejected']:
        return Response({'error': 'Invalid action. Must be "verify" or "reject".'}, status=status.HTTP_400_BAD_REQUEST)

    new_status = 'Verified' if action in ['verify', 'verified'] else 'Rejected'

    complaints_col = get_collection('complaints')
    existing = complaints_col.find_one({'complaint_id': complaint_id}) or complaints_col.find_one({'_id': complaint_id})

    if not existing:
        return Response({'error': 'Complaint not found.'}, status=status.HTTP_404_NOT_FOUND)

    now = datetime.datetime.now(datetime.timezone.utc).isoformat()
    update_data = {
        'status': new_status,
        'validator_remarks': remarks,
        'validator_name': payload.get('full_name', 'Validator'),
        'updated_at': now
    }

    complaints_col.update_one({'_id': existing['_id']}, {'$set': update_data})
    existing.update(update_data)

    return Response({
        'message': f'Complaint status updated to {new_status}.',
        'complaint': existing
    }, status=status.HTTP_200_OK)


@api_view(['GET'])
@jwt_required(allowed_roles=['official'])
def verified_complaints(request):
    """
    Official Queue: view verified and resolved complaints with search, category filtering, and sorting.
    """
    complaints_col = get_collection('complaints')

    # Get status filter, default to Verified and Resolved
    status_param = request.query_params.get('status', '').strip()
    category_param = request.query_params.get('category', '').strip()
    search_query = request.query_params.get('search', '').strip().lower()
    urgency_min = request.query_params.get('min_urgency', None)

    all_docs = complaints_col.find(sort_field='created_at', reverse=True)
    filtered = []

    for doc in all_docs:
        doc_status = doc.get('status', '')
        if doc_status not in ['Verified', 'Resolved']:
            if status_param and doc_status != status_param:
                continue
            if not status_param:
                continue

        if status_param and doc_status != status_param:
            continue

        if category_param and category_param != 'All' and doc.get('category') != category_param:
            continue

        if urgency_min and doc.get('urgency_score', 0) < int(urgency_min):
            continue

        if search_query:
            combined = f"{doc.get('complaint_id', '')} {doc.get('description', '')} {doc.get('address', '')} {doc.get('category', '')} {doc.get('citizen_name', '')}".lower()
            if search_query not in combined:
                continue

        filtered.append(doc)

    return Response({'complaints': filtered}, status=status.HTTP_200_OK)


@api_view(['POST'])
@jwt_required(allowed_roles=['official'])
def resolve_complaint(request, complaint_id):
    """Official Action: mark a complaint as Resolved with official remarks."""
    payload = request.user_payload
    remarks = request.data.get('official_remarks', '').strip()

    if not remarks:
        return Response({'error': 'Official resolution remarks are required.'}, status=status.HTTP_400_BAD_REQUEST)

    complaints_col = get_collection('complaints')
    existing = complaints_col.find_one({'complaint_id': complaint_id}) or complaints_col.find_one({'_id': complaint_id})

    if not existing:
        return Response({'error': 'Complaint not found.'}, status=status.HTTP_404_NOT_FOUND)

    now = datetime.datetime.now(datetime.timezone.utc).isoformat()
    update_data = {
        'status': 'Resolved',
        'official_remarks': remarks,
        'official_name': payload.get('full_name', 'Official'),
        'updated_at': now
    }

    complaints_col.update_one({'_id': existing['_id']}, {'$set': update_data})
    existing.update(update_data)

    return Response({
        'message': 'Complaint resolved successfully.',
        'complaint': existing
    }, status=status.HTTP_200_OK)
