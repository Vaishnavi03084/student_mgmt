# student_app/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db.models import Q, Count, Avg
from django.http import JsonResponse
from django.core.paginator import Paginator
from django.conf import settings
from .models import Student, Course, Enrollment, UserProfile
from .forms import EnhancedStudentForm, CustomAuthenticationForm, UserRegistrationForm, CourseForm
from .utils import send_student_welcome_email, send_bulk_email_to_students
import json

# Permission decorators
def admin_required(function=None):
    actual_decorator = user_passes_test(
        lambda u: u.is_authenticated and hasattr(u, 'userprofile') and u.userprofile.role == 'admin'
    )
    if function:
        return actual_decorator(function)
    return actual_decorator

def staff_required(function=None):
    actual_decorator = user_passes_test(
        lambda u: u.is_authenticated and hasattr(u, 'userprofile') and u.userprofile.role in ['admin', 'staff']
    )
    if function:
        return actual_decorator(function)
    return actual_decorator

def login_view(request):
    if request.method == 'POST':
        form = CustomAuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                
                # Set session data
                request.session['user_role'] = getattr(getattr(user, 'userprofile', None), 'role', 'guest')
                request.session['login_count'] = request.session.get('login_count', 0) + 1
                
                # Set cookie for last login
                response = redirect('dashboard')
                response.set_cookie('last_login', 'just_now', max_age=86400)
                
                messages.success(request, f'Welcome back, {username}!')
                return response
        messages.error(request, 'Invalid username or password.')
    else:
        form = CustomAuthenticationForm()
    
    return render(request, 'student_app/login.html', {'form': form})

def register_view(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            
            # Create user profile
            UserProfile.objects.create(
                user=user,
                role=form.cleaned_data['role']
            )
            
            messages.success(request, 'Account created successfully! Please log in.')
            return redirect('login')
    else:
        form = UserRegistrationForm()
    
    return render(request, 'student_app/register.html', {'form': form})

@login_required
def logout_view(request):
    logout(request)
    response = redirect('login')
    response.delete_cookie('last_login')
    messages.info(request, 'You have been logged out.')
    return response

@login_required
def dashboard(request):
    # Dashboard statistics
    total_students = Student.objects.count()
    active_students = Student.objects.filter(is_active=True).count()
    total_courses = Course.objects.count()
    
    # Department statistics
    dept_stats = Student.objects.values('department').annotate(count=Count('id'))
    
    # Recent students
    recent_students = Student.objects.order_by('-enrollment_date')[:5]
    
    # Get user role from profile
    user_role = getattr(request.user.userprofile, 'role', 'guest') if hasattr(request.user, 'userprofile') else 'guest'
    
    context = {
        'total_students': total_students,
        'active_students': active_students,
        'total_courses': total_courses,
        'dept_stats': dept_stats,
        'recent_students': recent_students,
        'user_role': user_role,
        'login_count': request.session.get('login_count', 0),
        'last_login_cookie': request.COOKIES.get('last_login', 'Never'),
    }
    return render(request, 'student_app/dashboard.html', context)

@staff_required
def student_list(request):
    department_filter = request.GET.get('department', '')
    year_filter = request.GET.get('year', '')
    search_query = request.GET.get('search', '')
    sort_by = request.GET.get('sort', 'student_id')
    
    students = Student.objects.all()
    
    if department_filter:
        students = students.filter(department=department_filter)
    
    if year_filter:
        students = students.filter(year=int(year_filter))
    
    if search_query:
        students = students.filter(
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query) |
            Q(student_id__icontains=search_query) |
            Q(email__icontains=search_query)
        )
    
    students = students.order_by(sort_by)
    
    context = {
        'students': students,
        'departments': Student.DEPARTMENT_CHOICES,
        'years': Student.YEAR_CHOICES,
        'current_filters': {
            'department': department_filter,
            'year': year_filter,
            'search': search_query,
            'sort': sort_by,
        },
        'login_count': request.session.get('login_count', 0),
        'user_role': getattr(request.user.userprofile, 'role', 'guest') if hasattr(request.user, 'userprofile') else 'guest',
        'last_login_cookie': request.COOKIES.get('last_login', 'Never'),
    }
    
    return render(request, 'student_app/student_list.html', context)

@staff_required
def student_create(request):
    if request.method == 'POST':
        form = EnhancedStudentForm(request.POST, request.FILES)
        if form.is_valid():
            student = form.save()
            
            # Send welcome email
            if send_student_welcome_email(student):
                messages.success(request, f'Student {student.get_full_name()} created successfully! Welcome email sent.')
            else:
                messages.success(request, f'Student {student.get_full_name()} created successfully! (Email failed to send)')
            
            return redirect('student_list')
    else:
        form = EnhancedStudentForm()
    
    return render(request, 'student_app/student_form.html', {'form': form, 'title': 'Add Student'})

@staff_required
def student_update(request, pk):
    student = get_object_or_404(Student, pk=pk)
    
    if request.method == 'POST':
        form = EnhancedStudentForm(request.POST, request.FILES, instance=student)
        if form.is_valid():
            student = form.save()
            messages.success(request, f'Student {student.get_full_name()} updated successfully!')
            return redirect('student_list')
    else:
        form = EnhancedStudentForm(instance=student)
    
    return render(request, 'student_app/student_form.html', {'form': form, 'title': 'Edit Student'})

@staff_required
def student_delete(request, pk):
    student = get_object_or_404(Student, pk=pk)
    
    if request.method == 'POST':
        student_name = student.get_full_name()
        student.delete()
        messages.success(request, f'Student {student_name} deleted successfully!')
        return redirect('student_list')
    
    return render(request, 'student_app/student_confirm_delete.html', {'student': student})

@staff_required
def student_detail(request, pk):
    student = get_object_or_404(Student, pk=pk)
    return render(request, 'student_app/student_detail.html', {'student': student})

@login_required
def statistics_view(request):
    # Department-wise statistics
    dept_stats = Student.objects.values('department').annotate(
        count=Count('id'),
        avg_gpa=Avg('gpa')
    )
    
    # Year-wise distribution
    year_stats = Student.objects.values('year').annotate(count=Count('id'))
    
    # GPA distribution
    gpa_ranges = {
        'excellent': Student.objects.filter(gpa__gte=3.5).count(),
        'good': Student.objects.filter(gpa__gte=2.5, gpa__lt=3.5).count(),
        'average': Student.objects.filter(gpa__gte=2.0, gpa__lt=2.5).count(),
        'poor': Student.objects.filter(gpa__lt=2.0).count(),
    }
    
    context = {
        'dept_stats': list(dept_stats),
        'year_stats': list(year_stats),
        'gpa_ranges': gpa_ranges,
        'total_students': Student.objects.count(),
        'average_gpa': Student.objects.aggregate(Avg('gpa'))['gpa__avg'] or 0,
    }
    return render(request, 'student_app/statistics.html', context)

@login_required
def chart_data_api(request):
    data = {
        'departments': [],
        'student_counts': [],
        'average_gpas': []
    }
    
    stats = Student.objects.values('department').annotate(
        count=Count('id'),
        avg_gpa=Avg('gpa')
    )
    
    for stat in stats:
        data['departments'].append(stat['department'])
        data['student_counts'].append(stat['count'])
        data['average_gpas'].append(float(stat['avg_gpa'] or 0))
    
    return JsonResponse(data)

# API view for AJAX operations
@login_required
def api_student_list(request):
    students = Student.objects.all().values('id', 'student_id', 'first_name', 'last_name', 'email', 'department', 'year', 'gpa')
    return JsonResponse(list(students), safe=False)

@staff_required
def bulk_email_view(request):
    """View for sending bulk emails to students"""
    students = Student.objects.all()
    
    if request.method == 'POST':
        subject = request.POST.get('subject', '').strip()
        message = request.POST.get('message', '').strip()
        selected_students = request.POST.getlist('selected_students')
        
        # Detailed debug information
        print("=" * 60)
        print("BULK EMAIL DEBUG INFORMATION:")
        print("=" * 60)
        print(f"Subject: '{subject}'")
        print(f"Message: '{message}'")
        print(f"Selected students raw: {selected_students}")
        print(f"Selected students type: {type(selected_students)}")
        print(f"Selected students count: {len(selected_students)}")
        
        # Print all POST data
        print("All POST data:")
        for key, value in request.POST.lists():
            print(f"  {key}: {value}")
        
        print("=" * 60)
        
        if subject and message and selected_students:
            # Convert string IDs to integers
            try:
                student_ids = [int(student_id) for student_id in selected_students]
                target_students = students.filter(id__in=student_ids)
                
                print(f"Converted student IDs: {student_ids}")
                print(f"Found {target_students.count()} students")
                
                if target_students.exists():
                    # Send bulk email
                    if send_bulk_email_to_students(target_students, subject, message):
                        messages.success(request, 
                            f'Bulk email sent successfully to {len(target_students)} students! '
                            f'Check the console for email details.'
                        )
                    else:
                        messages.error(request, 'Failed to send bulk email. Please try again.')
                else:
                    messages.error(request, 'No valid students selected. Please check your selection.')
                    
            except ValueError as e:
                print(f"Error converting student IDs: {e}")
                messages.error(request, 'Invalid student selection. Please try again.')
            
            return redirect('bulk_email')
        else:
            error_msg = 'Please fill all fields and select at least one student.'
            if not subject:
                error_msg += ' Subject is required.'
            if not message:
                error_msg += ' Message is required.'
            if not selected_students:
                error_msg += ' No students selected.'
            messages.error(request, error_msg)
    
    # Paginate students
    paginator = Paginator(students, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'students': students,
        'total_students': students.count(),
    }
    return render(request, 'student_app/bulk_email.html', context)

@staff_required
def course_management(request):
    """View for managing courses"""
    courses = Course.objects.all()
    
    if request.method == 'POST':
        form = CourseForm(request.POST)
        if form.is_valid():
            course = form.save()
            messages.success(request, f'Course {course.course_code} created successfully!')
            return redirect('course_management')
    else:
        form = CourseForm()
    
    context = {
        'courses': courses,
        'form': form,
    }
    return render(request, 'student_app/course_management.html', context)

@staff_required
def enroll_student(request, student_id):
    """Enroll student in courses"""
    student = get_object_or_404(Student, id=student_id)
    courses = Course.objects.all()
    
    if request.method == 'POST':
        selected_courses = request.POST.getlist('courses')
        
        # Remove existing enrollments and add new ones
        Enrollment.objects.filter(student=student).delete()
        
        for course_id in selected_courses:
            course = get_object_or_404(Course, id=course_id)
            Enrollment.objects.create(student=student, course=course)
        
        messages.success(request, f'Student {student.get_full_name()} enrolled in {len(selected_courses)} courses successfully!')
        return redirect('student_list')
    
    # Get currently enrolled courses
    enrolled_courses = Enrollment.objects.filter(student=student).values_list('course_id', flat=True)
    
    context = {
        'student': student,
        'courses': courses,
        'enrolled_courses': list(enrolled_courses),
    }
    return render(request, 'student_app/enroll_student.html', context)


@staff_required
def email_config_check(request):
    """Check email configuration status"""
    from .utils import check_email_configuration
    from django.conf import settings
    
    config_info = {
        'EMAIL_BACKEND': settings.EMAIL_BACKEND,
        'EMAIL_HOST': settings.EMAIL_HOST,
        'EMAIL_PORT': settings.EMAIL_PORT,
        'EMAIL_USE_TLS': settings.EMAIL_USE_TLS,
        'EMAIL_HOST_USER': settings.EMAIL_HOST_USER,
        'DEFAULT_FROM_EMAIL': settings.DEFAULT_FROM_EMAIL,
    }
    
    # Check configuration
    is_valid, message = check_email_configuration()
    
    if is_valid:
        messages.success(request, message)
    else:
        messages.error(request, message)
    
    # Show configuration (mask password)
    config_display = config_info.copy()
    if config_display['EMAIL_HOST_USER']:
        config_display['EMAIL_HOST_USER'] = config_display['EMAIL_HOST_USER']
    config_display['EMAIL_HOST_PASSWORD'] = '••••••••' if settings.EMAIL_HOST_PASSWORD else 'Not set'
    
    messages.info(request, f"Current configuration: {config_display}")
    
    return redirect('dashboard')
# ===== ADD THESE FUNCTIONS AT THE END OF YOUR views.py =====

@staff_required
def test_real_email(request):
    """Test real email configuration"""
    try:
        # Test with a simple email
        recipient = request.user.email or 'test@example.com'
        
        # Try to send a test email
        send_mail(
            subject='✅ Test Real Email - Student Management System',
            message='Congratulations! Your real email configuration is working correctly!\n\n'
                   'This email confirms that your Gmail setup is working properly with the Student Management System.',
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[recipient],
            fail_silently=False,
        )
        
        messages.success(request, f'✅ Real test email sent successfully to {recipient}! Please check your inbox.')
        
    except Exception as e:
        error_msg = str(e)
        messages.error(request, f'❌ Failed to send real email: {error_msg}')
        
        # Provide helpful troubleshooting tips
        if "Authentication" in error_msg or "credentials" in error_msg.lower():
            messages.info(request, '🔑 Gmail Troubleshooting:')
            messages.info(request, '1. Make sure 2-Factor Authentication is enabled on your Gmail')
            messages.info(request, '2. Generate an App Password (not your regular password)')
            messages.info(request, '3. Check email_config.py has correct credentials')
        elif "connection" in error_msg.lower():
            messages.info(request, '🌐 Network Issue: Check your internet connection')
    
    return redirect('dashboard')

@staff_required
def email_config_check(request):
    """Check email configuration status"""
    from django.conf import settings
    
    config_info = {
        'EMAIL_BACKEND': settings.EMAIL_BACKEND,
        'EMAIL_HOST': settings.EMAIL_HOST,
        'EMAIL_PORT': settings.EMAIL_PORT,
        'EMAIL_USE_TLS': settings.EMAIL_USE_TLS,
        'EMAIL_HOST_USER': settings.EMAIL_HOST_USER,
        'DEFAULT_FROM_EMAIL': settings.DEFAULT_FROM_EMAIL,
    }
    
    # Check if we have credentials
    has_credentials = bool(settings.EMAIL_HOST_USER and settings.EMAIL_HOST_PASSWORD)
    
    if has_credentials:
        messages.success(request, '✅ Email credentials are configured')
    else:
        messages.error(request, '❌ Email credentials are missing')
    
    # Show configuration (mask password)
    config_display = config_info.copy()
    if config_display['EMAIL_HOST_USER']:
        config_display['EMAIL_HOST_USER'] = config_display['EMAIL_HOST_USER']
    config_display['EMAIL_HOST_PASSWORD'] = '••••••••' if settings.EMAIL_HOST_PASSWORD else 'Not set'
    
    # Display configuration info
    messages.info(request, f"📧 Current configuration: Backend={config_display['EMAIL_BACKEND']}")
    messages.info(request, f"📧 Server: {config_display['EMAIL_HOST']}:{config_display['EMAIL_PORT']}")
    messages.info(request, f"📧 TLS: {config_display['EMAIL_USE_TLS']}")
    messages.info(request, f"📧 From: {config_display['DEFAULT_FROM_EMAIL']}")
    
    # Check if it's Gmail
    if 'gmail.com' in str(config_display['EMAIL_HOST_USER']).lower():
        messages.info(request, '📧 Using Gmail - Make sure you have:')
        messages.info(request, '   1. ✅ 2-Factor Authentication enabled')
        messages.info(request, '   2. ✅ App Password generated (not regular password)')
    
    return redirect('dashboard')