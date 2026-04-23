from django.urls import path
from . import views

urlpatterns = [
    # Auth
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('', views.dashboard, name='dashboard'),

    # Patients
    path('patients/', views.patient_list, name='patient_list'),
    path('patients/add/', views.patient_add, name='patient_add'),
    path('patients/<int:pk>/', views.patient_detail, name='patient_detail'),
    path('patients/<int:pk>/edit/', views.patient_edit, name='patient_edit'),
    path('patients/<int:pk>/delete/', views.patient_delete, name='patient_delete'),
    path('patients/<int:pk>/pdf/', views.patient_pdf, name='patient_pdf'),          # 📄 NEW

    # Doctors
    path('doctors/', views.doctor_list, name='doctor_list'),
    path('doctors/add/', views.doctor_add, name='doctor_add'),
    path('doctors/<int:pk>/edit/', views.doctor_edit, name='doctor_edit'),
    path('doctors/<int:pk>/delete/', views.doctor_delete, name='doctor_delete'),

    # Appointments
    path('appointments/', views.appointment_list, name='appointment_list'),
    path('appointments/add/', views.appointment_add, name='appointment_add'),
    path('appointments/<int:pk>/edit/', views.appointment_edit, name='appointment_edit'),
    path('appointments/<int:pk>/delete/', views.appointment_delete, name='appointment_delete'),
    path('appointments/<int:pk>/pdf/', views.appointment_pdf, name='appointment_pdf'),  # 📄 NEW

    # Medical Records
    path('records/', views.record_list, name='record_list'),
    path('records/add/', views.record_add, name='record_add'),
    path('records/<int:pk>/edit/', views.record_edit, name='record_edit'),
    path('records/<int:pk>/delete/', views.record_delete, name='record_delete'),
    path('records/<int:pk>/pdf/', views.record_pdf, name='record_pdf'),              # 📄 NEW

    # Medicines
    path('medicines/', views.medicine_list, name='medicine_list'),
    path('medicines/add/', views.medicine_add, name='medicine_add'),
    path('medicines/<int:pk>/edit/', views.medicine_edit, name='medicine_edit'),
    path('medicines/<int:pk>/delete/', views.medicine_delete, name='medicine_delete'),

    # Search
    path('search/', views.global_search, name='global_search'),
    path('search/ajax/', views.ajax_search, name='ajax_search'),                    # 🔍 NEW

    # Notifications
    path('notifications/', views.notification_list, name='notification_list'),                      # 🔔 NEW
    path('notifications/<int:pk>/read/', views.notification_mark_read, name='notification_mark_read'),
    path('notifications/read-all/', views.notification_mark_all_read, name='notification_mark_all_read'),

    # User Management (Admin only)
    path('users/', views.user_list, name='user_list'),
    path('users/add/', views.user_add, name='user_add'),
    path('users/<int:pk>/edit/', views.user_edit, name='user_edit'),
    path('users/<int:pk>/delete/', views.user_delete, name='user_delete'),

    # Calendar
    path('calendar/', views.calendar_view, name='calendar'),

    # Profile
    path('profile/', views.profile_view, name='profile'),

    # Report
    path('report/', views.report_view, name='report'),

    # Export CSV
    path('export/patients/', views.export_patients_csv, name='export_patients_csv'),
    path('export/appointments/', views.export_appointments_csv, name='export_appointments_csv'),
    path('export/medicines/', views.export_medicines_csv, name='export_medicines_csv'),
]