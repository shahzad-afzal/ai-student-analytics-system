from django.urls import path
from django.contrib.auth import views as auth_views
from . import views
from django.shortcuts import redirect

# ------------------ Home redirect ------------------
def home(request):
    return redirect("login")  # project run hote hi login page open

urlpatterns = [
    path("", home),  # default home -> login

    # ------------------ Admin ------------------
    path("generate-report/", views.generate_full_report, name="generate_report"),
    path("admin-dashboard/", views.admin_dashboard, name="admin_dashboard"),
    
    path("manage/students/", views.manage_students, name="manage_students"),
    path("manage/students/add/", views.add_student, name="add_student"),
    path("manage/students/edit/<int:student_id>/", views.edit_student, name="edit_student"),
    path("manage/students/delete/<int:student_id>/", views.delete_student, name="delete_student"),
    path("manage/students/<int:student_id>/ai-summary/", views.student_ai_summary, name="student_ai_summary"),
    
    path("manage/teachers/", views.manage_teachers, name="manage_teachers"),
    path("manage/teachers/add/", views.add_teacher, name="add_teacher"),
    path("manage/teachers/edit/<int:teacher_id>/", views.edit_teacher, name="edit_teacher"),
    path("manage/teachers/delete/<int:teacher_id>/", views.delete_teacher, name="delete_teacher"),

    path("manage/courses/", views.manage_courses, name="manage_courses"),
    path("manage/courses/add/", views.add_course_admin, name="add_course_admin"),
    path("manage/courses/edit/<int:course_id>/", views.edit_course_admin, name="edit_course_admin"),
    path("manage/courses/delete/<int:course_id>/", views.delete_course_admin, name="delete_course_admin"),
    path("manage/courses/<int:course_id>/enroll/", views.enroll_student, name="enroll_student"),

    # ------------------ Teacher ------------------
    path("teacher-dashboard/", views.teacher_dashboard, name="teacher_dashboard"),
    path("teacher/add-course/", views.add_course, name="add_course"),
    path("teacher/edit-course/<int:course_id>/", views.edit_course, name="edit_course"),
    path("teacher/delete-course/<int:course_id>/", views.delete_course, name="delete_course"),
    path("teacher/course/<int:course_id>/students/", views.enrolled_students, name="enrolled_students"),

    # ------------------ Student ------------------
    path("student-dashboard/", views.student_dashboard, name="student_dashboard"),
    path("student/edit-profile/", views.edit_profile, name="edit_profile"),

    # ------------------ Auth ------------------
    path("register/", views.register, name="register"),
    path("role-redirect/", views.role_redirect, name="role_redirect"),
    path("login/", auth_views.LoginView.as_view(
        template_name="core/login.html",
        redirect_authenticated_user=True  # login page se auto redirect dashboard
    ), name="login"),
    path("logout/", auth_views.LogoutView.as_view(next_page="login"), name="logout"),
]