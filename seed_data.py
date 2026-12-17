import os
import django
import datetime
import random
import uuid
import hashlib

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'jansetu_backend.settings')
django.setup()

from database import get_collection
from authentication.utils import hash_password

def seed_database():
    print("🌱 Starting JanSetu Database Seeding...")

    users_col = get_collection('users')
    complaints_col = get_collection('complaints')

    # Seed Sample Users
    sample_users = [
        {
            '_id': 'usr-citizen-01',
            'user_id': 'usr-citizen-01',
            'username': 'citizen1',
            'email': 'citizen1@jansetu.gov.in',
            'password': hash_password('password123'),
            'full_name': 'Rajesh Kumar',
            'phone': '9876543210',
            'role': 'citizen',
            'department': '',
            'created_at': datetime.datetime.now(datetime.timezone.utc).isoformat()
        },
        {
            '_id': 'usr-validator-01',
            'user_id': 'usr-validator-01',
            'username': 'validator1',
            'email': 'validator1@jansetu.gov.in',
            'password': hash_password('password123'),
            'full_name': 'Priya Sharma (Field Inspector)',
            'phone': '9812345678',
            'role': 'validator',
            'department': 'Public Complaints Validation Cell',
            'created_at': datetime.datetime.now(datetime.timezone.utc).isoformat()
        },
        {
            '_id': 'usr-official-01',
            'user_id': 'usr-official-01',
            'username': 'official1',
            'email': 'official1@jansetu.gov.in',
            'password': hash_password('password123'),
            'full_name': 'Amit Varma (Executive Officer)',
            'phone': '9900112233',
            'role': 'official',
            'department': 'Municipal Infrastructure & Waste Management',
            'created_at': datetime.datetime.now(datetime.timezone.utc).isoformat()
        }
    ]

    for u in sample_users:
        existing = users_col.find_one({'username': u['username']})
        if not existing:
            users_col.insert_one(u)
            print(f"  ✓ Created user: {u['username']} ({u['role']})")
        else:
            print(f"  • User {u['username']} already exists.")

    # Seed Sample Complaints
    sample_complaints = [
        {
            '_id': 'JS-2026-1001',
            'complaint_id': 'JS-2026-1001',
            'citizen_id': 'usr-citizen-01',
            'citizen_name': 'Rajesh Kumar',
            'citizen_email': 'citizen1@jansetu.gov.in',
            'category': 'Sanitation & Garbage',
            'original_category': 'Sanitation & Garbage',
            'description': 'Overflowing municipal garbage bin near Sector 4 Market creating severe health hazard and foul odor.',
            'original_description': 'Overflowing garbage bin near Sector 4 Market, call my mobile 9876543210 urgently.',
            'audio': '',
            'transcript': "[Audio Intake]: 'Hello authorities, garbage has not been collected in Sector 4 for 4 days. Please clean it up immediately.'",
            'summary': 'Citizen reported uncollected overflowing garbage at Sector 4 Market causing sanitation hazard.',
            'urgency_score': 9,
            'photo_evidence': '',
            'latitude': 19.0760,
            'longitude': 72.8777,
            'address': 'Sector 4 Main Market Road, Mumbai, Maharashtra',
            'status': 'Pending Validation',
            'validator_remarks': '',
            'official_remarks': '',
            'complaint_pin': '482910',
            'sha256_hash': hashlib.sha256('JS-2026-1001|usr-citizen-01|garbagesector4'.encode('utf-8')).hexdigest(),
            'ai_engine': 'Google Gemini 1.5 Flash',
            'created_at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
            'updated_at': datetime.datetime.now(datetime.timezone.utc).isoformat()
        },
        {
            '_id': 'JS-2026-1002',
            'complaint_id': 'JS-2026-1002',
            'citizen_id': 'usr-citizen-01',
            'citizen_name': 'Rajesh Kumar',
            'citizen_email': 'citizen1@jansetu.gov.in',
            'category': 'Roads & Infrastructure',
            'original_category': 'Roads & Infrastructure',
            'description': 'Hazardous deep pothole on MG Road near Public School causing frequent two-wheeler skidding accidents.',
            'original_description': 'Deep pothole on MG Road near Public School.',
            'audio': '',
            'transcript': "[Text Intake]: Deep pothole on MG Road near Public School.",
            'summary': 'Deep road pothole reported on MG Road causing traffic safety risks.',
            'urgency_score': 8,
            'photo_evidence': '',
            'latitude': 19.0820,
            'longitude': 72.8810,
            'address': 'MG Road Junction, Opp Public School, Mumbai',
            'status': 'Verified',
            'validator_remarks': 'Verified via field report and location photos. Escalated to Highways department.',
            'validator_name': 'Priya Sharma (Field Inspector)',
            'official_remarks': '',
            'complaint_pin': '918234',
            'sha256_hash': hashlib.sha256('JS-2026-1002|usr-citizen-01|mgroadpothole'.encode('utf-8')).hexdigest(),
            'ai_engine': 'Google Gemini 1.5 Flash',
            'created_at': (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=1)).isoformat(),
            'updated_at': datetime.datetime.now(datetime.timezone.utc).isoformat()
        },
        {
            '_id': 'JS-2026-1003',
            'complaint_id': 'JS-2026-1003',
            'citizen_id': 'usr-citizen-01',
            'citizen_name': 'Rajesh Kumar',
            'citizen_email': 'citizen1@jansetu.gov.in',
            'category': 'Water Supply & Sewage',
            'original_category': 'Water Supply & Sewage',
            'description': 'Main pipeline leakage near Block C overhead tank wasting clean drinking water.',
            'original_description': 'Water pipeline leakage at Block C overhead tank.',
            'audio': '',
            'transcript': "[Audio Intake]: Water pipeline burst at Block C.",
            'summary': 'Pipeline leakage reported causing clean water loss in Block C.',
            'urgency_score': 7,
            'photo_evidence': '',
            'latitude': 19.0900,
            'longitude': 72.8900,
            'address': 'Block C Water Works, Mumbai',
            'status': 'Resolved',
            'validator_remarks': 'Verified pipeline leak. Urgency score confirmed as 7.',
            'validator_name': 'Priya Sharma (Field Inspector)',
            'official_remarks': 'Municipal Maintenance Crew dispatched. Pipeline seal replaced and normal water supply restored.',
            'official_name': 'Amit Varma (Executive Officer)',
            'complaint_pin': '771239',
            'sha256_hash': hashlib.sha256('JS-2026-1003|usr-citizen-01|waterpipeleak'.encode('utf-8')).hexdigest(),
            'ai_engine': 'Google Gemini 1.5 Flash',
            'created_at': (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=2)).isoformat(),
            'updated_at': datetime.datetime.now(datetime.timezone.utc).isoformat()
        }
    ]

    for c in sample_complaints:
        existing = complaints_col.find_one({'complaint_id': c['complaint_id']})
        if not existing:
            complaints_col.insert_one(c)
            print(f"  ✓ Created complaint: {c['complaint_id']} ({c['status']})")
        else:
            print(f"  • Complaint {c['complaint_id']} already exists.")

    print("\n✨ JanSetu Seeding Complete! Credentials:")
    print("  👤 Citizen Role:   username: citizen1   | password: password123")
    print("  🔍 Validator Role: username: validator1 | password: password123")
    print("  🏛 Official Role:  username: official1  | password: password123")

if __name__ == '__main__':
    seed_database()
