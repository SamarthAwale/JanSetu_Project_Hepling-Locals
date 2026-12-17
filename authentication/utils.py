import datetime
import jwt
import bcrypt
from functools import wraps
from rest_framework.response import Response
from rest_framework import status
from django.conf import settings

def hash_password(password: str) -> str:
    """Hash plain text password using bcrypt."""
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed.decode('utf-8')

def check_password(password: str, hashed_password: str) -> bool:
    """Verify password against bcrypt hash."""
    try:
        return bcrypt.checkpw(password.encode('utf-8'), hashed_password.encode('utf-8'))
    except Exception:
        return False

def generate_jwt_token(user_data: dict) -> str:
    """Generate JWT token with user payload and expiration."""
    exp = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(
        hours=getattr(settings, 'JWT_EXPIRATION_HOURS', 24)
    )
    payload = {
        'user_id': str(user_data.get('user_id') or user_data.get('_id')),
        'username': user_data.get('username'),
        'email': user_data.get('email'),
        'role': user_data.get('role'),
        'full_name': user_data.get('full_name'),
        'department': user_data.get('department', ''),
        'exp': exp
    }
    token = jwt.encode(payload, settings.JWT_SECRET, algorithm='HS256')
    return token

def decode_jwt_token(token: str) -> dict:
    """Decode and validate JWT token."""
    try:
        payload = jwt.decode(token, settings.JWT_SECRET, algorithms=['HS256'])
        return payload
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None

def jwt_required(allowed_roles=None):
    """
    Decorator for DRF view functions requiring a valid JWT token.
    Optional role restriction (e.g. ['citizen'], ['validator'], ['official']).
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            auth_header = request.headers.get('Authorization', '')
            if not auth_header:

                auth_header = request.META.get('HTTP_AUTHORIZATION', '')

            if not auth_header or not auth_header.startswith('Bearer '):
                return Response(
                    {'error': 'Authorization header missing or invalid format (Bearer token required).'},
                    status=status.HTTP_401_UNAUTHORIZED
                )

            token = auth_header.split(' ')[1]
            payload = decode_jwt_token(token)
            if not payload:
                return Response(
                    {'error': 'Token has expired or is invalid.'},
                    status=status.HTTP_401_UNAUTHORIZED
                )

            if allowed_roles:
                user_role = payload.get('role', '')
                if user_role not in allowed_roles:
                    return Response(
                        {'error': f'Permission denied. Role ({user_role}) is not authorized for this resource.'},
                        status=status.HTTP_403_FORBIDDEN
                    )

            request.user_payload = payload
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator
