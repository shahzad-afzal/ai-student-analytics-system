from django.contrib import admin
from .models import Student, Course, Enrollment

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ("user", "name", "email", "age", "enrolled_on")
    search_fields = ("name", "email", "user__username")
    list_filter = ("enrolled_on",)

@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("title", "duration", "assigned_teacher")
    search_fields = ("title",)
    list_filter = ("assigned_teacher",)

@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ("student", "course", "enrollment_date")
    search_fields = ("student__user__username", "course__title")
    list_filter = ("enrollment_date",)
