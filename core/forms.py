from django import forms
from core.models import Student, Course
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User, Group

class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ["user", "name", "email", "age"]

class CourseForm(forms.ModelForm):
    """Used by Admin - includes teacher assignment dropdown."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Only show users in Teacher group
        try:
            teacher_group = Group.objects.get(name="Teacher")
            self.fields['assigned_teacher'].queryset = teacher_group.user_set.all()
            self.fields['assigned_teacher'].empty_label = "-- Select a Teacher --"
        except Group.DoesNotExist:
            self.fields['assigned_teacher'].queryset = User.objects.none()

    class Meta:
        model = Course
        fields = ["title", "description", "duration", "assigned_teacher"]


class TeacherCourseForm(forms.ModelForm):
    """Used by Teacher - NO teacher dropdown, auto-assigned in the view."""
    class Meta:
        model = Course
        fields = ["title", "description", "duration"]

class TeacherForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ["username", "email", "first_name", "last_name"]

class CustomUserCreationForm(UserCreationForm):
    ROLE_CHOICES = [
        ("Admin", "Admin"),
        ("Teacher", "Teacher"),
        ("Student", "Student"),
    ]
    role = forms.ChoiceField(choices=ROLE_CHOICES)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = UserCreationForm.Meta.fields + ("role",)
