"""
URL configuration for oro_dtr project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path

from core import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.landing, name='landing'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('employees/', views.employee_list, name='employee_list'),
    path('employees/new/', views.employee_form, name='employee_create'),
    path('employees/<int:pk>/edit/', views.employee_form, name='employee_edit'),
    path('face-registration/', views.face_registration, name='face_registration'),
    path('station/', views.attendance_station, name='attendance_station'),
    path('logs/', views.attendance_logs, name='attendance_logs'),
    path('failed-attempts/', views.failed_attempts, name='failed_attempts'),
    path('failed-attempts/<int:pk>/review/', views.review_failed_attempt, name='review_failed_attempt'),
    path('manual-override/', views.manual_override, name='manual_override'),
    path('reports/', views.dtr_reports, name='dtr_reports'),
    path('reports/<int:pk>/download/', views.download_report, name='download_report'),
    path('employee-portal/', views.employee_portal, name='employee_portal'),
    path('audit-logs/', views.audit_logs, name='audit_logs'),
    path('stations/', views.device_stations, name='device_stations'),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
