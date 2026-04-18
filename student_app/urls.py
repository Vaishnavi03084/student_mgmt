# student_app/urls.py
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from . import views

urlpatterns = [
    path('', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('students/', views.student_list, name='student_list'),
    path('students/add/', views.student_create, name='student_create'),
    path('students/<int:pk>/edit/', views.student_update, name='student_update'),
    path('students/<int:pk>/delete/', views.student_delete, name='student_delete'),
    path('students/<int:pk>/', views.student_detail, name='student_detail'),
    path('statistics/', views.statistics_view, name='statistics'),
    path('api/chart-data/', views.chart_data_api, name='chart_data'),
    path('api/students/', views.api_student_list, name='api_student_list'),
    path('bulk-email/', views.bulk_email_view, name='bulk_email'),
    path('courses/', views.course_management, name='course_management'),
    path('students/<int:student_id>/enroll/', views.enroll_student, name='enroll_student'),
    path('test-real-email/', views.test_real_email, name='test_real_email'),
    path('email-config-check/', views.email_config_check, name='email_config_check'),
    
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)