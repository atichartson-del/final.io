from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages


def role_required(*roles):
    """Decorator จำกัดสิทธิ์เข้าถึง view ตาม role"""
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect('login')
            # superuser เข้าได้ทุกหน้า
            if request.user.is_superuser:
                return view_func(request, *args, **kwargs)
            try:
                user_role = request.user.profile.role
                if user_role in roles:
                    return view_func(request, *args, **kwargs)
            except Exception:
                pass
            messages.error(request, '❌ คุณไม่มีสิทธิ์เข้าถึงหน้านี้')
            return redirect('dashboard')
        return wrapper
    return decorator


# Shortcut decorators
def admin_required(view_func):
    """เฉพาะ Admin เท่านั้น"""
    return role_required('admin')(view_func)


def doctor_or_admin(view_func):
    """Doctor และ Admin"""
    return role_required('admin', 'doctor')(view_func)


def staff_required(view_func):
    """Admin, Doctor, Receptionist (ทุก staff)"""
    return role_required('admin', 'doctor', 'receptionist')(view_func)