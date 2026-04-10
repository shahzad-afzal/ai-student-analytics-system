from django.shortcuts import redirect
from django.contrib.auth.decorators import login_required

def role_required(role_name):
    def decorator(view_func):
        @login_required(login_url='login')
        def wrapper(request, *args, **kwargs):
            if request.user.groups.filter(name=role_name).exists():
                return view_func(request, *args, **kwargs)
            
            # If authenticated but wrong role, redirect to their home
            if request.user.groups.filter(name="Admin").exists():
                return redirect("admin_dashboard")
            elif request.user.groups.filter(name="Teacher").exists():
                return redirect("teacher_dashboard")
            elif request.user.groups.filter(name="Student").exists():
                return redirect("student_dashboard")
            
            return redirect("login")
        return wrapper
    return decorator
