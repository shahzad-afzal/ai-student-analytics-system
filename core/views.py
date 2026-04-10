from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.core.paginator import Paginator
from core.models import Student, Course, Enrollment
from core.forms import CourseForm, TeacherCourseForm, StudentForm, CustomUserCreationForm, TeacherForm
from core.decorators import role_required
from core.services import get_gemini_response
from django.contrib.auth import login
from django.contrib.auth.models import User, Group

# ------------------ Admin Views ------------------

@role_required("Admin")
def admin_dashboard(request):
    students = Student.objects.all()
    courses = Course.objects.all()
    enrollments = Enrollment.objects.all()
    teachers = Group.objects.get(name="Teacher").user_set.all() if Group.objects.filter(name="Teacher").exists() else []

    return render(request, "core/admin_dashboard.html", {
        "students": students,
        "courses": courses,
        "enrollments": enrollments,
        "teachers": teachers
    })

# Student CRUD
@role_required("Admin")
def manage_students(request):
    students = Student.objects.prefetch_related('enrollment_set__course__assigned_teacher').all()
    query = request.GET.get("q")
    age_filter = request.GET.get("age")
    
    if query:
        students = students.filter(user__username__icontains=query)
    if age_filter:
        students = students.filter(age=age_filter)
        
    paginator = Paginator(students, 5)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)
    return render(request, "core/manage_students.html", {"page_obj": page_obj})

@role_required("Admin")
def add_student(request):
    if request.method == "POST":
        form = StudentForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("manage_students")
    else:
        form = StudentForm()
    return render(request, "core/student_form.html", {"form": form})

@role_required("Admin")
def edit_student(request, student_id):
    student = get_object_or_404(Student, id=student_id)
    if request.method == "POST":
        form = StudentForm(request.POST, instance=student)
        if form.is_valid():
            form.save()
            return redirect("manage_students")
    else:
        form = StudentForm(instance=student)
    return render(request, "core/student_form.html", {"form": form})

@role_required("Admin")
def delete_student(request, student_id):
    student = get_object_or_404(Student, id=student_id)
    student.delete()
    return redirect("manage_students")

# Course CRUD
@role_required("Admin")
def manage_courses(request):
    courses = Course.objects.all()
    query = request.GET.get("q")
    teacher_filter = request.GET.get("teacher_id")

    if query:
        courses = courses.filter(title__icontains=query)
    if teacher_filter:
        courses = courses.filter(assigned_teacher_id=teacher_filter)
        
    paginator = Paginator(courses, 5)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)
    teachers = Group.objects.get(name="Teacher").user_set.all() if Group.objects.filter(name="Teacher").exists() else []
    
    return render(request, "core/manage_courses.html", {"page_obj": page_obj, "teachers": teachers})

@role_required("Admin")
def add_course_admin(request):
    if request.method == "POST":
        form = CourseForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("manage_courses")
    else:
        form = CourseForm()
    return render(request, "core/course_form.html", {"form": form})

@role_required("Admin")
def edit_course_admin(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    if request.method == "POST":
        form = CourseForm(request.POST, instance=course)
        if form.is_valid():
            form.save()
            return redirect("manage_courses")
    else:
        form = CourseForm(instance=course)
    return render(request, "core/course_form.html", {"form": form})

@role_required("Admin")
def delete_course_admin(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    course.delete()
    return redirect("manage_courses")

# Teacher CRUD (Admin)
@role_required("Admin")
def manage_teachers(request):
    group, created = Group.objects.get_or_create(name="Teacher")
    teachers = group.user_set.all()
    
    query = request.GET.get("q")
    if query:
        teachers = teachers.filter(username__icontains=query)
        
    paginator = Paginator(teachers, 5)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)
    
    return render(request, "core/manage_teachers.html", {"page_obj": page_obj})

@role_required("Admin")
def add_teacher(request):
    if request.method == "POST":
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            group, created = Group.objects.get_or_create(name="Teacher")
            user.groups.add(group)
            return redirect("manage_teachers")
    else:
        form = CustomUserCreationForm(initial={"role": "Teacher"})
    return render(request, "core/teacher_form_admin.html", {"form": form, "action": "Add"})

@role_required("Admin")
def edit_teacher(request, teacher_id):
    teacher = get_object_or_404(User, id=teacher_id)
    if request.method == "POST":
        form = TeacherForm(request.POST, instance=teacher)
        if form.is_valid():
            form.save()
            return redirect("manage_teachers")
    else:
        form = TeacherForm(instance=teacher)
    return render(request, "core/teacher_form_admin.html", {"form": form, "action": "Edit"})

@role_required("Admin")
def delete_teacher(request, teacher_id):
    teacher = get_object_or_404(User, id=teacher_id)
    teacher.delete()
    return redirect("manage_teachers")

# Enrollment Management
@role_required("Admin")
def enroll_student(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    if request.method == "POST":
        student_id = request.POST.get("student_id")
        student = get_object_or_404(Student, id=student_id)
        Enrollment.objects.create(student=student, course=course)
        return redirect("manage_courses")
    students = Student.objects.all()
    return render(request, "core/enroll_student.html", {"course": course, "students": students})


# ------------------ Teacher Views ------------------

@role_required("Teacher")
def teacher_dashboard(request):
    courses = Course.objects.filter(assigned_teacher=request.user)
    query = request.GET.get("q")
    if query:
        courses = courses.filter(title__icontains=query)
    paginator = Paginator(courses, 5)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)
    return render(request, "core/teacher_dashboard.html", {"page_obj": page_obj})

@role_required("Teacher")
def add_course(request):
    if request.method == "POST":
        form = TeacherCourseForm(request.POST)
        if form.is_valid():
            course = form.save(commit=False)
            course.assigned_teacher = request.user  # Auto-assign logged-in teacher
            course.save()
            messages.success(request, "Course added successfully!")
            return redirect("teacher_dashboard")
    else:
        form = TeacherCourseForm()
    return render(request, "core/course_form.html", {"form": form, "is_teacher": True})

@role_required("Teacher")
def edit_course(request, course_id):
    # Only allow teacher to edit their OWN courses
    course = get_object_or_404(Course, id=course_id, assigned_teacher=request.user)
    if request.method == "POST":
        form = TeacherCourseForm(request.POST, instance=course)
        if form.is_valid():
            form.save()  # assigned_teacher stays unchanged
            messages.success(request, "Course updated successfully!")
            return redirect("teacher_dashboard")
    else:
        form = TeacherCourseForm(instance=course)
    return render(request, "core/course_form.html", {"form": form, "course": course, "is_teacher": True})

@role_required("Teacher")
def delete_course(request, course_id):
    course = get_object_or_404(Course, id=course_id, assigned_teacher=request.user)
    course.delete()
    return redirect("teacher_dashboard")

@role_required("Teacher")
def enrolled_students(request, course_id):
    course = get_object_or_404(Course, id=course_id, assigned_teacher=request.user)
    enrollments = Enrollment.objects.filter(course=course)
    return render(request, "core/enrolled_students.html", {"course": course, "enrollments": enrollments})


# ------------------ Student Views ------------------

@role_required("Student")
def student_dashboard(request):
    student = Student.objects.get(user=request.user)
    enrollments = Enrollment.objects.filter(student=student)
    return render(request, "core/student_dashboard.html", {
        "student": student,
        "enrollments": enrollments
    })

@role_required("Student")
def edit_profile(request):
    student = Student.objects.get(user=request.user)
    if request.method == "POST":
        form = StudentForm(request.POST, instance=student)
        if form.is_valid():
            form.save()
            return redirect("student_dashboard")
    else:
        form = StudentForm(instance=student)
    return render(request, "core/student_profile_form.html", {"form": form})


# ------------------ Auth ------------------


def register(request):
    if request.method == "POST":
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            role = form.cleaned_data["role"]

            # Group ko automatically create ya get karo
            group, created = Group.objects.get_or_create(name=role)
            user.groups.add(group)

            # Agar user Admin hai to usko Django Admin (backend) ka access de do
            if role == "Admin":
                user.is_staff = True
                user.is_superuser = True
                user.save()

            # Agar Student hai to Student model ka object bhi bana do (Profile ke taur par)
            if role == "Student":
                # Default age=18 (user baad mein edit profile se change kar sakta hai)
                Student.objects.create(user=user, age=18)

            # Show success message
            messages.success(request, f"Registration successful! You can now log in as {role}.")

            # Success hone ke baad login page pe bhej do
            return redirect("login")
    else:
        form = CustomUserCreationForm()
    
    return render(request, "core/register.html", {"form": form})

def role_redirect(request):
    if request.user.groups.filter(name="Admin").exists():
        return redirect("admin_dashboard")
    elif request.user.groups.filter(name="Teacher").exists():
        return redirect("teacher_dashboard")
    elif request.user.groups.filter(name="Student").exists():
        return redirect("student_dashboard")
    else:
        return redirect("login")

# ------------------ AI LLM Views (Admin) ------------------

@role_required("Admin")
def student_ai_summary(request, student_id):
    student = get_object_or_404(Student, id=student_id)
    enrollments = student.enrollment_set.select_related('course', 'course__assigned_teacher').all()
    
    # Analyze workload
    course_list = [f"'{en.course.title}' (taught by {en.course.assigned_teacher.username})" for en in enrollments]
    courses_text = ", ".join(course_list) if course_list else "no courses"
    
    prompt = f"""
    You are an AI assistant for a Student Management System. 
    Write a cohesive 3-sentence professional performance and workload summary for a student named '{student.user.username}' who is {student.age} years old.
    They are currently enrolled in: {courses_text}.
    Format the output nicely. If they are not enrolled in any courses, state that they should register. Keep it supportive but highly analytical.
    """
    
    ai_content = get_gemini_response(prompt.strip())
    
    return render(request, "core/ai_student_summary.html", {
        "student": student,
        "ai_content": ai_content
    })

@role_required("Admin")
def generate_full_report(request):
    total_students = Student.objects.count()
    total_courses = Course.objects.count()
    total_teachers = Group.objects.get(name="Teacher").user_set.count() if Group.objects.filter(name="Teacher").exists() else 0
    total_enrollments = Enrollment.objects.count()
    
    prompt = f"""
    You are an AI Executive Administrator for a generalized Student Management System.
    Write a comprehensive but concise system-wide enrollment report.
    Here is our raw system data:
    - Total Registered Students: {total_students}
    - Total Courses Offered: {total_courses}
    - Total Active Teachers: {total_teachers}
    - Total Student Enrollments Processed: {total_enrollments}
    
    Please provide an analysis of this data, point out any interesting ratios (like student to teacher ratio, or average enrollments per student), and provide 2-3 strategic recommendations for the school's administration.
    Format your response purely in valid HTML tags that can be directly embedded into a UI safely. E.g. use <h2>, <p>, <ul>, <li>, and <strong> tags. Do NOT wrap them in Markdown codeblocks (like ```html), just output raw parsed HTML strings.
    """
    
    ai_content = get_gemini_response(prompt.strip())
    
    return render(request, "core/ai_full_report.html", {
        "report_content": ai_content
    })
