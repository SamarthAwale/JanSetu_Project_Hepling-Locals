# JanSetu – AI-Powered Citizen Grievance Management System

**JanSetu** ("People's Bridge") is a production-ready, AI-driven full-stack portal designed to streamline citizen grievance intake, automated verification, PII sanitization, priority urgency calculation, and departmental resolution.

---

## 🌟 Key Features

1. **Multi-Role Authentication & Role-Based Access Control**:
   - **Citizen**: Submit voice/text grievances, attach live camera photos, auto-detect GPS location, view cryptographic tracking details, track history.
   - **Validator**: Review pending grievances, inspect PII removal, listen to audio recordings, verify or reject reports with remarks.
   - **Official**: Departmental desk to search, filter by urgency score and category, view evidence, add official resolution remarks, and mark grievances as Resolved.

2. **Google Gemini AI Integration with Fallback Mock Engine**:
   - Automated audio transcription & voice intake.
   - Personally Identifiable Information (PII) removal (scrubbing names, phone numbers, Aadhaar IDs, emails).
   - Executive complaint summarization.
   - Automatic category verification & urgency scoring (1 to 10 scale).
   - Seamless fallback to a realistic offline Mock AI engine if `GEMINI_API_KEY` is not provided.

3. **Data Security & Cryptographic Proof**:
   - Unique Complaint ID (e.g. `JS-2026-1001`).
   - 6-Digit Public Tracking PIN.
   - Cryptographic SHA-256 integrity hash generated for every complaint.
   - Secure Bcrypt password hashing & JWT Bearer token authentication.

4. **Modern Responsive UI / UX**:
   - Designed with modern Indian government portal aesthetics, tricolor accents, glassmorphism, and responsive CSS grid.
   - Microphone recording using WebRTC MediaRecorder API.
   - Live Camera photo capture using MediaDevices API.
   - Geolocation GPS auto-detection.
   - Dark / Light Mode theme toggle.
   - Multilingual support for **English**, **Hindi (हिंदी)**, **Marathi (मराठी)**, **Kannada (ಕನ್ನಡ)**, and **Bengali (বাংলা)**.

---

## 📁 Project Structure

```text
jansetu/
├── jansetu_backend/        # Django Project Settings & Config
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── __init__.py
├── authentication/         # JWT Auth, Bcrypt hashing, User models & APIs
│   ├── views.py
│   ├── utils.py
│   └── urls.py
├── complaints/             # Grievance intake, tracking, validation & resolution
│   ├── views.py
│   └── urls.py
├── ai_services/            # Google Gemini 1.5 Flash client & Mock AI engine
│   └── gemini_service.py
├── analytics/              # Platform statistics & dashboard metrics
│   ├── views.py
│   └── urls.py
├── database.py             # Database abstraction layer (MongoDB Atlas / PyMongo with JSON fallback)
├── static/
│   ├── css/styles.css      # Portal Design System, Dark mode & Glassmorphism
│   └── js/
│       ├── app.js          # Core app script (Auth, Toasts, Themes)
│       ├── i18n.js         # Multilingual translations (EN, HI, MR, KN, BN)
│       ├── media.js        # WebRTC Microphone, Camera & GPS Location
│       ├── citizen.js      # Citizen intake & timeline logic
│       ├── validator.js    # Validator pending queue logic
│       └── official.js     # Official desk, search & filtering logic
├── templates/              # Responsive HTML Page Templates
│   ├── index.html          # Landing Page & Portal Switcher
│   ├── login.html          # Login Page
│   ├── register.html       # User Registration
│   ├── citizen_dashboard.html   # Citizen Portal
│   ├── validator_dashboard.html # Validator Console
│   ├── official_dashboard.html  # Official Resolution Desk
│   └── track.html          # Public Tracking Desk
├── seed_data.py            # Pre-populates test users and sample complaints
├── requirements.txt        # Python backend dependencies
├── .env.example            # Environment variables template
├── manage.py
└── README.md
```

---

## 🚀 Quick Setup & Execution Guide

### 1. Prerequisites
- Python 3.10+
- (Optional) MongoDB Atlas URI or local MongoDB instance (if unconfigured, JanSetu automatically uses persistent JSON storage fallback).
- (Optional) Google Gemini API Key.

### 2. Environment Setup

Create a virtual environment and install requirements:
```bash
# Clone or navigate to project directory
cd jansetu

# Install dependencies
python3 -m pip install -r requirements.txt
```

Create a `.env` file from the example:
```bash
cp .env.example .env
```

Configure your `.env` variables:
```env
SECRET_KEY=jansetu-super-secret-key-change-in-production-2026!@#$
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
JWT_SECRET=jansetu-jwt-secret-key-2026-secure
MONGODB_URI=mongodb://localhost:27017/jansetu_db
GEMINI_API_KEY=your_gemini_api_key_here
```

### 3. Seed Sample Data

Run the seeding script to populate initial demo accounts and test complaints across all user roles:
```bash
python3 seed_data.py
```

### 4. Run the Local Server

```bash
python3 manage.py runserver 8000
```

Open your browser and visit:
👉 **`http://127.0.0.1:8000/`**

---

## 🔑 Demo Login Credentials

| Role | Username | Password | Access Rights |
| :--- | :--- | :--- | :--- |
| **Citizen** | `citizen1` | `password123` | Voice/Text submission, camera photos, GPS, receipt generation, complaint timeline tracking |
| **Validator** | `validator1` | `password123` | Inspect pending complaints, listen to audio recordings, verify or reject complaints with remarks |
| **Official** | `official1` | `password123` | View verified queue, search & filter by category/urgency, submit official remarks, mark Resolved |

---

## 📡 REST API Documentation

### Authentication Endpoints
- `POST /api/auth/register/`: Register a new user (`citizen`, `validator`, `official`).
- `POST /api/auth/login/`: Authenticate user and receive JWT bearer token.
- `GET /api/auth/profile/`: Fetch profile details of currently logged-in user.
- `GET /api/auth/verify-token/`: Validate active JWT token.

### Complaint Endpoints
- `POST /api/complaints/submit/` *(Citizen)*: Submit grievance payload with audio, photo, GPS location & trigger AI engine.
- `GET /api/complaints/my/` *(Citizen)*: Retrieve list of citizen's submitted complaints.
- `GET /api/complaints/track/?id=...&pin=...` *(Public)*: Public tracking endpoint by Complaint ID and PIN.
- `GET /api/complaints/pending/` *(Validator)*: Retrieve pending validation queue.
- `POST /api/complaints/<id>/validate/` *(Validator)*: Update complaint status to `Verified` or `Rejected`.
- `GET /api/complaints/verified/` *(Official)*: Retrieve verified complaints list with search & filter query params.
- `POST /api/complaints/<id>/resolve/` *(Official)*: Mark complaint as `Resolved` with resolution remarks.

### Analytics Endpoints
- `GET /api/analytics/`: Returns total complaints, breakdown by status, category stats, and average urgency score.

---

## 🛡 License & Compliance

Built for public governance innovation, compliant with security best practices including bcrypt password hashing, PII sanitization, and cryptographic SHA-256 grievance verification.
