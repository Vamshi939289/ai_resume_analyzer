from functools import wraps
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied


def role_required(*roles):
    """Allow only users whose role is in `roles` ('seeker', 'recruiter', 'admin')."""
    def decorator(view):
        @wraps(view)
        @login_required
        def wrapper(request, *args, **kwargs):
            user = request.user
            allowed = user.role in roles or (user.is_superuser and "admin" in roles)
            if not allowed:
                raise PermissionDenied
            return view(request, *args, **kwargs)
        return wrapper
    return decorator
