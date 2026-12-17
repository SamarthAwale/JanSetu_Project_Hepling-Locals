import datetime
import uuid
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from database import get_collection
from authentication.utils import hash_password, check_password, generate_jwt_token, jwt_required

VALID_ROLES = ['citizen', 'validator', 'official']

@api_view(['POST'])
def register_user(request):
    """
    Register a new user in MongoDB Users collection.
    Roles: 'citizen', 'validator', 'official'
    """
    data = request.data
    username = data.get('username', '').strip()
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')
    full_name = data.get('full_name', '').strip()
    phone = data.get('phone', '').strip()
    role = data.get('role', 'citizen').lower()
    department = data.get('department', '').strip()

    if not username or not email or not password or not full_name:
        return Response(
            {'error': 'Username, email, password, and full name are required.'},
            status=status.HTTP_400_BAD_REQUEST
        )

    if role not in VALID_ROLES:
        return Response(
            {'error': f'Invalid role. Allowed roles are: {", ".join(VALID_ROLES)}'},
            status=status.HTTP_400_BAD_REQUEST
        )

    users_col = get_collection('users')

    existing_username = users_col.find_one({'username': username})
    if existing_username:
        return Response(
            {'error': 'Username is already taken.'},
            status=status.HTTP_400_BAD_REQUEST
        )

    existing_email = users_col.find_one({'email': email})
    if existing_email:
        return Response(
            {'error': 'Email address is already registered.'},
            status=status.HTTP_400_BAD_REQUEST
        )

    user_id = str(uuid.uuid4())
    hashed_pwd = hash_password(password)

    user_doc = {
        'user_id': user_id,
        '_id': user_id,
        'username': username,
        'email': email,
        'password': hashed_pwd,
        'full_name': full_name,
        'phone': phone,
        'role': role,
        'department': department if role == 'official' else '',
        'created_at': datetime.datetime.now(datetime.timezone.utc).isoformat()
    }

    users_col.insert_one(user_doc)

    token = generate_jwt_token(user_doc)

    user_response = {
        'user_id': user_id,
        'username': username,
        'email': email,
        'full_name': full_name,
        'phone': phone,
        'role': role,
        'department': user_doc['department'],
    }

    return Response({
        'message': 'User registered successfully.',
        'token': token,
        'user': user_response
    }, status=status.HTTP_201_CREATED)


@api_view(['POST'])
def login_user(request):
    """
    Authenticate user with username/email and password, returning JWT token.
    """
    data = request.data
    login_id = data.get('username', '').strip() or data.get('email', '').strip().lower()
    password = data.get('password', '')

    if not login_id or not password:
        return Response(
            {'error': 'Username/Email and password are required.'},
            status=status.HTTP_400_BAD_REQUEST
        )

    users_col = get_collection('users')

    user = users_col.find_one({'username': login_id})
    if not user:
        user = users_col.find_one({'email': login_id.lower()})

    if not user:
        return Response(
            {'error': 'Invalid username/email or password.'},
            status=status.HTTP_401_UNAUTHORIZED
        )

    if not check_password(password, user.get('password', '')):
        return Response(
            {'error': 'Invalid username/email or password.'},
            status=status.HTTP_401_UNAUTHORIZED
        )

    token = generate_jwt_token(user)

    user_response = {
        'user_id': user.get('user_id') or str(user.get('_id')),
        'username': user.get('username'),
        'email': user.get('email'),
        'full_name': user.get('full_name'),
        'phone': user.get('phone', ''),
        'role': user.get('role'),
        'department': user.get('department', ''),
    }

    return Response({
        'message': 'Login successful.',
        'token': token,
        'user': user_response
    }, status=status.HTTP_200_OK)


@api_view(['GET'])
@jwt_required()
def get_profile(request):
    """Return profile details of logged-in user."""
    payload = request.user_payload
    users_col = get_collection('users')
    user = users_col.find_one({'user_id': payload.get('user_id')})
    if not user:
        user = users_col.find_one({'_id': payload.get('user_id')})

    if not user:
        return Response({'error': 'User not found.'}, status=status.HTTP_404_NOT_FOUND)

    return Response({
        'user_id': user.get('user_id') or str(user.get('_id')),
        'username': user.get('username'),
        'email': user.get('email'),
        'full_name': user.get('full_name'),
        'phone': user.get('phone', ''),
        'role': user.get('role'),
        'department': user.get('department', ''),
        'created_at': user.get('created_at')
    }, status=status.HTTP_200_OK)


@api_view(['GET'])
@jwt_required()
def verify_token(request):
    """Verify that current JWT token is active and valid."""
    return Response({'valid': True, 'user': request.user_payload}, status=status.HTTP_200_OK)
