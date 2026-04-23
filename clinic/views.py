from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Q, Count
from django.utils import timezone
from django.http import JsonResponse, HttpResponse
from django.core.paginator import Paginator
from datetime import date, timedelta
import csv
from io import BytesIO
from pathlib import Path

from django.conf import settings

from .models import Patient, Doctor, Appointment, MedicalRecord, Medicine, Notification, UserProfile
from .forms import (LoginForm, PatientForm, DoctorForm,
                    AppointmentForm, MedicalRecordForm, MedicineForm,
                    SearchForm, UserForm, UserProfileForm)
from .decorators import role_required, admin_required, doctor_or_admin, staff_required


# ==================== Helper: PDF ====================
# xhtml2pdf ใช้เฉพาะชื่อฟอนต์ใน context.fontList — การ register กับ reportlab อย่างเดียวไม่พอ
# @font-face บน Windows มีบั๊ก path + ไฟล์ temp — จึงแทรกฟอนต์ TTF ลงใน pisaContext หลังสร้าง context
PDF_THAI_TTF_CANDIDATES = (
    settings.BASE_DIR / 'clinic' / 'static' / 'clinic' / 'fonts' / 'NotoSansThai-Regular.ttf',
    Path(r'C:\Windows\Fonts\THSarabunNew.ttf'),
    Path(r'C:\Windows\Fonts\THSarabun.ttf'),
)


def _resolve_thai_ttf_path():
    for p in PDF_THAI_TTF_CANDIDATES:
        if p.is_file():
            return p
    return None


def _inject_thai_font_into_pisa_context(ctx):
    from reportlab.lib.fonts import addMapping
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont

    path = _resolve_thai_ttf_path()
    if not path or ctx.fontList.get('clinicthai'):
        return
    font_name = 'ClinicThai'
    full_name = f'{font_name}_00'
    try:
        pdfmetrics.registerFont(TTFont(full_name, str(path)))
    except Exception:
        return
    for bold in (0, 1):
        for italic in (0, 1):
            slot = f'{font_name}_{bold}{italic}'
            if slot not in ctx.fontList:
                addMapping(font_name, bold, italic, full_name)
    ctx.registerFont(font_name, [font_name.lower(), full_name])


def render_to_pdf(template_src, context_dict=None):
    from django.template.loader import get_template
    from xhtml2pdf import pisa
    from xhtml2pdf import context as x2p_context

    _orig_pisa_context_init = x2p_context.pisaContext.__init__

    def _pisa_context_init_patch(self, path='', debug=0, capacity=-1):
        _orig_pisa_context_init(self, path, debug, capacity)
        _inject_thai_font_into_pisa_context(self)

    if context_dict is None:
        context_dict = {}
    template = get_template(template_src)
    html = template.render(context_dict)
    result = BytesIO()
    x2p_context.pisaContext.__init__ = _pisa_context_init_patch
    try:
        pdf = pisa.pisaDocument(BytesIO(html.encode('utf-8')), result, encoding='utf-8')
    finally:
        x2p_context.pisaContext.__init__ = _orig_pisa_context_init
    if not pdf.err:
        return result.getvalue()
    return None


# ==================== Helper: Auto Notifications ====================
def create_auto_notifications(user):
    """สร้างการแจ้งเตือนอัตโนมัติ: ยาใกล้หมด + นัดพรุ่งนี้"""
    today = date.today()
    tomorrow = today + timedelta(days=1)

    # ยาใกล้หมด
    low_meds = Medicine.objects.filter(quantity__lte=10)
    for med in low_meds:
        Notification.objects.get_or_create(
            user=user,
            notification_type='low_stock',
            reference_id=med.pk,
            is_read=False,
            defaults={
                'title': f'⚠️ ยาใกล้หมด: {med.name}',
                'message': f'ยา {med.name} เหลือเพียง {med.quantity} {med.get_unit_display()} กรุณาเติมสต็อก',
            }
        )

    # นัดพรุ่งนี้
    tomorrow_apps = Appointment.objects.filter(date=tomorrow, status='confirmed')
    for app in tomorrow_apps:
        Notification.objects.get_or_create(
            user=user,
            notification_type='appointment',
            reference_id=app.pk,
            is_read=False,
            defaults={
                'title': f'📅 นัดหมายพรุ่งนี้: {app.patient}',
                'message': f'นัดกับ {app.doctor} เวลา {app.time.strftime("%H:%M")} น. อาการ: {app.symptoms or "-"}',
            }
        )


# ==================== Auth ====================
def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    form = LoginForm(request, data=request.POST or None)
    if request.method == 'POST' and form.is_valid():
        login(request, form.get_user())
        return redirect('dashboard')
    return render(request, 'clinic/auth/login.html', {'form': form})


@login_required
def logout_view(request):
    logout(request)
    return redirect('login')


# ==================== Dashboard ====================
@login_required
def dashboard(request):
    today = date.today()
    create_auto_notifications(request.user)

    total_patients     = Patient.objects.count()
    total_doctors      = Doctor.objects.count()
    today_appointments = Appointment.objects.filter(date=today).count()
    low_medicines      = Medicine.objects.filter(quantity__lte=10).count()

    appointments_today = Appointment.objects.filter(date=today).select_related('patient', 'doctor')

    week_labels, week_counts = [], []
    for i in range(6, -1, -1):
        d = today - timedelta(days=i)
        week_labels.append(d.strftime('%d/%m'))
        week_counts.append(Appointment.objects.filter(date=d).count())

    status_data    = Appointment.objects.values('status').annotate(count=Count('status'))
    status_labels  = [s['status'] for s in status_data]
    status_counts  = [s['count'] for s in status_data]

    context = {
        'total_patients': total_patients,
        'total_doctors': total_doctors,
        'today_appointments': today_appointments,
        'low_medicines': low_medicines,
        'appointments_today': appointments_today,
        'week_labels': week_labels,
        'week_counts': week_counts,
        'status_labels': status_labels,
        'status_counts': status_counts,
    }
    return render(request, 'clinic/dashboard.html', context)


# ==================== Patient ====================
@login_required
@staff_required
def patient_list(request):
    q          = request.GET.get('q', '')
    gender     = request.GET.get('gender', '')
    blood_type = request.GET.get('blood_type', '')
    blood_types = ['A+', 'A-', 'B+', 'B-', 'O+', 'O-', 'AB+', 'AB-']

    patients = Patient.objects.all()
    if q:
        patients = patients.filter(
            Q(first_name__icontains=q) | Q(last_name__icontains=q) |
            Q(id_card__icontains=q) | Q(phone__icontains=q)
        )
    if gender:
        patients = patients.filter(gender=gender)
    if blood_type:
        patients = patients.filter(blood_type=blood_type)

    # Pagination
    paginator  = Paginator(patients, 10)
    page_obj   = paginator.get_page(request.GET.get('page'))

    return render(request, 'clinic/patient/list.html', {
        'patients': page_obj, 'page_obj': page_obj,
        'q': q, 'gender': gender, 'blood_type': blood_type, 'blood_types': blood_types,
    })


@login_required
def patient_detail(request, pk):
    patient      = get_object_or_404(Patient, pk=pk)
    appointments = patient.appointments.select_related('doctor').order_by('-date')[:5]
    records      = patient.records.select_related('doctor').order_by('-visit_date')[:5]
    return render(request, 'clinic/patient/detail.html', {
        'patient': patient, 'appointments': appointments, 'records': records,
    })


@login_required
@staff_required
def patient_add(request):
    form = PatientForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'เพิ่มข้อมูลผู้ป่วยเรียบร้อยแล้ว')
        return redirect('patient_list')
    return render(request, 'clinic/patient/form.html', {'form': form, 'title': 'เพิ่มผู้ป่วย'})


@login_required
@staff_required
def patient_edit(request, pk):
    patient = get_object_or_404(Patient, pk=pk)
    form    = PatientForm(request.POST or None, request.FILES or None, instance=patient)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'แก้ไขข้อมูลผู้ป่วยเรียบร้อยแล้ว')
        return redirect('patient_detail', pk=pk)
    return render(request, 'clinic/patient/form.html', {
        'form': form, 'title': 'แก้ไขข้อมูลผู้ป่วย', 'patient': patient
    })


@login_required
@admin_required
def patient_delete(request, pk):
    patient = get_object_or_404(Patient, pk=pk)
    if request.method == 'POST':
        patient.delete()
        messages.success(request, 'ลบข้อมูลผู้ป่วยเรียบร้อยแล้ว')
        return redirect('patient_list')
    return render(request, 'clinic/confirm_delete.html', {'obj': patient, 'title': 'ลบผู้ป่วย'})


@login_required
def patient_pdf(request, pk):
    patient      = get_object_or_404(Patient, pk=pk)
    records      = patient.records.select_related('doctor').order_by('-visit_date')
    appointments = patient.appointments.select_related('doctor').order_by('-date')
    pdf = render_to_pdf('clinic/pdf/patient_pdf.html', {
        'patient': patient, 'records': records,
        'appointments': appointments, 'today': date.today(),
    })
    if pdf:
        response = HttpResponse(pdf, content_type='application/pdf')
        response['Content-Disposition'] = f'filename="patient_{pk}.pdf"'
        return response
    return HttpResponse('เกิดข้อผิดพลาดในการสร้าง PDF', status=400)


# ==================== Doctor ====================
@login_required
@admin_required
def doctor_list(request):
    q       = request.GET.get('q', '')
    doctors = Doctor.objects.all()
    if q:
        doctors = doctors.filter(
            Q(first_name__icontains=q) | Q(last_name__icontains=q) | Q(specialty__icontains=q)
        )
    paginator = Paginator(doctors, 10)
    page_obj  = paginator.get_page(request.GET.get('page'))
    return render(request, 'clinic/doctor/list.html', {'doctors': page_obj, 'page_obj': page_obj, 'q': q})


@login_required
@admin_required
def doctor_add(request):
    form = DoctorForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'เพิ่มข้อมูลแพทย์เรียบร้อยแล้ว')
        return redirect('doctor_list')
    return render(request, 'clinic/doctor/form.html', {'form': form, 'title': 'เพิ่มแพทย์'})


@login_required
@admin_required
def doctor_edit(request, pk):
    doctor = get_object_or_404(Doctor, pk=pk)
    form   = DoctorForm(request.POST or None, instance=doctor)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'แก้ไขข้อมูลแพทย์เรียบร้อยแล้ว')
        return redirect('doctor_list')
    return render(request, 'clinic/doctor/form.html', {'form': form, 'title': 'แก้ไขข้อมูลแพทย์'})


@login_required
@admin_required
def doctor_delete(request, pk):
    doctor = get_object_or_404(Doctor, pk=pk)
    if request.method == 'POST':
        doctor.delete()
        messages.success(request, 'ลบข้อมูลแพทย์เรียบร้อยแล้ว')
        return redirect('doctor_list')
    return render(request, 'clinic/confirm_delete.html', {'obj': doctor, 'title': 'ลบแพทย์'})


# ==================== Appointment ====================
@login_required
def appointment_list(request):
    q           = request.GET.get('q', '')
    status      = request.GET.get('status', '')
    date_filter = request.GET.get('date', '')

    appointments = Appointment.objects.select_related('patient', 'doctor').all()

    # Doctor เห็นเฉพาะนัดของตัวเอง
    try:
        if request.user.profile.role == 'doctor':
            appointments = appointments.filter(doctor__user=request.user)
    except Exception:
        pass

    if q:
        appointments = appointments.filter(
            Q(patient__first_name__icontains=q) | Q(patient__last_name__icontains=q) |
            Q(doctor__first_name__icontains=q)
        )
    if status:
        appointments = appointments.filter(status=status)
    if date_filter:
        appointments = appointments.filter(date=date_filter)

    paginator = Paginator(appointments, 10)
    page_obj  = paginator.get_page(request.GET.get('page'))

    return render(request, 'clinic/appointment/list.html', {
        'appointments': page_obj, 'page_obj': page_obj,
        'q': q, 'status': status, 'date_filter': date_filter,
        'status_choices': Appointment.STATUS_CHOICES,
    })


@login_required
@staff_required
def appointment_add(request):
    form = AppointmentForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'เพิ่มการนัดหมายเรียบร้อยแล้ว')
        return redirect('appointment_list')
    return render(request, 'clinic/appointment/form.html', {'form': form, 'title': 'เพิ่มการนัดหมาย'})


@login_required
@staff_required
def appointment_edit(request, pk):
    appointment = get_object_or_404(Appointment, pk=pk)
    form        = AppointmentForm(request.POST or None, instance=appointment)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'แก้ไขการนัดหมายเรียบร้อยแล้ว')
        return redirect('appointment_list')
    return render(request, 'clinic/appointment/form.html', {'form': form, 'title': 'แก้ไขการนัดหมาย'})


@login_required
@admin_required
def appointment_delete(request, pk):
    appointment = get_object_or_404(Appointment, pk=pk)
    if request.method == 'POST':
        appointment.delete()
        messages.success(request, 'ลบการนัดหมายเรียบร้อยแล้ว')
        return redirect('appointment_list')
    return render(request, 'clinic/confirm_delete.html', {'obj': appointment, 'title': 'ลบการนัดหมาย'})


@login_required
def appointment_pdf(request, pk):
    appointment = get_object_or_404(Appointment, pk=pk)
    pdf = render_to_pdf('clinic/pdf/appointment_pdf.html', {
        'appointment': appointment, 'today': date.today(),
    })
    if pdf:
        response = HttpResponse(pdf, content_type='application/pdf')
        response['Content-Disposition'] = f'filename="appointment_{pk}.pdf"'
        return response
    return HttpResponse('เกิดข้อผิดพลาดในการสร้าง PDF', status=400)


# ==================== Medical Record ====================
@login_required
def record_list(request):
    q       = request.GET.get('q', '')
    records = MedicalRecord.objects.select_related('patient', 'doctor').all()

    try:
        if request.user.profile.role == 'doctor':
            records = records.filter(doctor__user=request.user)
    except Exception:
        pass

    if q:
        records = records.filter(
            Q(patient__first_name__icontains=q) | Q(patient__last_name__icontains=q) |
            Q(diagnosis__icontains=q)
        )

    paginator = Paginator(records, 10)
    page_obj  = paginator.get_page(request.GET.get('page'))
    return render(request, 'clinic/record/list.html', {'records': page_obj, 'page_obj': page_obj, 'q': q})


@login_required
@doctor_or_admin
def record_add(request):
    form = MedicalRecordForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'บันทึกผลการรักษาเรียบร้อยแล้ว')
        return redirect('record_list')
    return render(request, 'clinic/record/form.html', {'form': form, 'title': 'บันทึกผลการรักษา'})


@login_required
@doctor_or_admin
def record_edit(request, pk):
    record = get_object_or_404(MedicalRecord, pk=pk)
    form   = MedicalRecordForm(request.POST or None, request.FILES or None, instance=record)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'แก้ไขผลการรักษาเรียบร้อยแล้ว')
        return redirect('record_list')
    return render(request, 'clinic/record/form.html', {'form': form, 'title': 'แก้ไขผลการรักษา'})


@login_required
@admin_required
def record_delete(request, pk):
    record = get_object_or_404(MedicalRecord, pk=pk)
    if request.method == 'POST':
        record.delete()
        messages.success(request, 'ลบบันทึกเรียบร้อยแล้ว')
        return redirect('record_list')
    return render(request, 'clinic/confirm_delete.html', {'obj': record, 'title': 'ลบบันทึกการรักษา'})


@login_required
def record_pdf(request, pk):
    record = get_object_or_404(MedicalRecord, pk=pk)
    pdf = render_to_pdf('clinic/pdf/record_pdf.html', {
        'record': record, 'today': date.today(),
    })
    if pdf:
        response = HttpResponse(pdf, content_type='application/pdf')
        response['Content-Disposition'] = f'filename="record_{pk}.pdf"'
        return response
    return HttpResponse('เกิดข้อผิดพลาดในการสร้าง PDF', status=400)


# ==================== Medicine ====================
@login_required
def medicine_list(request):
    q         = request.GET.get('q', '')
    low       = request.GET.get('low', '')
    medicines = Medicine.objects.all()
    if q:
        medicines = medicines.filter(name__icontains=q)
    if low:
        medicines = medicines.filter(quantity__lte=10)

    paginator = Paginator(medicines, 10)
    page_obj  = paginator.get_page(request.GET.get('page'))
    return render(request, 'clinic/medicine/list.html', {
        'medicines': page_obj, 'page_obj': page_obj, 'q': q, 'low': low,
    })


@login_required
@admin_required
def medicine_add(request):
    form = MedicineForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'เพิ่มข้อมูลยาเรียบร้อยแล้ว')
        return redirect('medicine_list')
    return render(request, 'clinic/medicine/form.html', {'form': form, 'title': 'เพิ่มยา'})


@login_required
@admin_required
def medicine_edit(request, pk):
    medicine = get_object_or_404(Medicine, pk=pk)
    form     = MedicineForm(request.POST or None, instance=medicine)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'แก้ไขข้อมูลยาเรียบร้อยแล้ว')
        return redirect('medicine_list')
    return render(request, 'clinic/medicine/form.html', {'form': form, 'title': 'แก้ไขข้อมูลยา'})


@login_required
@admin_required
def medicine_delete(request, pk):
    medicine = get_object_or_404(Medicine, pk=pk)
    if request.method == 'POST':
        medicine.delete()
        messages.success(request, 'ลบข้อมูลยาเรียบร้อยแล้ว')
        return redirect('medicine_list')
    return render(request, 'clinic/confirm_delete.html', {'obj': medicine, 'title': 'ลบข้อมูลยา'})


# ==================== Global Search ====================
@login_required
def global_search(request):
    q = request.GET.get('q', '')
    patients, appointments, records = [], [], []
    if q:
        patients = Patient.objects.filter(
            Q(first_name__icontains=q) | Q(last_name__icontains=q) | Q(id_card__icontains=q)
        )
        appointments = Appointment.objects.filter(
            Q(patient__first_name__icontains=q) | Q(patient__last_name__icontains=q)
        ).select_related('patient', 'doctor')
        records = MedicalRecord.objects.filter(
            Q(patient__first_name__icontains=q) | Q(diagnosis__icontains=q)
        ).select_related('patient', 'doctor')
    return render(request, 'clinic/search.html', {
        'q': q, 'patients': patients, 'appointments': appointments, 'records': records,
    })


# ==================== AJAX Search (Live Search) ====================
@login_required
def ajax_search(request):
    """คืน JSON สำหรับ live search ใน navbar"""
    q       = request.GET.get('q', '').strip()
    results = []

    if len(q) >= 2:
        # ค้นหาผู้ป่วย
        for p in Patient.objects.filter(
            Q(first_name__icontains=q) | Q(last_name__icontains=q) | Q(id_card__icontains=q)
        )[:5]:
            results.append({
                'type': 'ผู้ป่วย', 'icon': '👤',
                'label': str(p), 'sub': p.id_card,
                'url': f'/patients/{p.pk}/',
            })

        # ค้นหาแพทย์
        for d in Doctor.objects.filter(
            Q(first_name__icontains=q) | Q(last_name__icontains=q)
        )[:3]:
            results.append({
                'type': 'แพทย์', 'icon': '🩺',
                'label': str(d), 'sub': d.get_specialty_display(),
                'url': '/doctors/',
            })

        # ค้นหายา
        for m in Medicine.objects.filter(name__icontains=q)[:3]:
            results.append({
                'type': 'ยา', 'icon': '💊',
                'label': m.name, 'sub': f'คงเหลือ {m.quantity} {m.get_unit_display()}',
                'url': '/medicines/',
            })

    return JsonResponse({'results': results, 'query': q})


# ==================== Notifications ====================
@login_required
def notification_list(request):
    notifications = Notification.objects.filter(user=request.user).order_by('-created_at')
    # Mark all as read when opening the list
    paginator = Paginator(notifications, 20)
    page_obj  = paginator.get_page(request.GET.get('page'))
    return render(request, 'clinic/notification/list.html', {
        'notifications': page_obj, 'page_obj': page_obj,
    })


@login_required
def notification_mark_read(request, pk):
    notif = get_object_or_404(Notification, pk=pk, user=request.user)
    notif.is_read = True
    notif.save()
    return redirect('notification_list')


@login_required
def notification_mark_all_read(request):
    Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
    messages.success(request, '✅ อ่านการแจ้งเตือนทั้งหมดแล้ว')
    return redirect('notification_list')


# ==================== User Management (Admin Only) ====================
@login_required
@admin_required
def user_list(request):
    users = User.objects.select_related('profile').order_by('username')
    return render(request, 'clinic/user/list.html', {'users': users})


@login_required
@admin_required
def user_add(request):
    if request.method == 'POST':
        user_form    = UserForm(request.POST)
        profile_form = UserProfileForm(request.POST)
        if user_form.is_valid() and profile_form.is_valid():
            user = user_form.save(commit=False)
            user.set_password(user_form.cleaned_data['password'])
            user.save()
            profile      = profile_form.save(commit=False)
            profile.user = user
            profile.save()
            messages.success(request, f'✅ เพิ่มผู้ใช้ {user.username} ({profile.get_role_display()}) เรียบร้อยแล้ว')
            return redirect('user_list')
    else:
        user_form    = UserForm()
        profile_form = UserProfileForm()
    return render(request, 'clinic/user/form.html', {
        'user_form': user_form, 'profile_form': profile_form, 'title': 'เพิ่มผู้ใช้งาน',
    })


@login_required
@admin_required
def user_edit(request, pk):
    edit_user = get_object_or_404(User, pk=pk)
    try:
        profile = edit_user.profile
    except Exception:
        profile = UserProfile(user=edit_user)

    if request.method == 'POST':
        profile_form = UserProfileForm(request.POST, instance=profile)
        if profile_form.is_valid():
            profile_form.save()
            messages.success(request, f'✅ แก้ไขสิทธิ์ผู้ใช้ {edit_user.username} เรียบร้อยแล้ว')
            return redirect('user_list')
    else:
        profile_form = UserProfileForm(instance=profile)
    return render(request, 'clinic/user/form.html', {
        'profile_form': profile_form, 'edit_user': edit_user,
        'title': f'แก้ไขสิทธิ์: {edit_user.username}',
    })


@login_required
@admin_required
def user_delete(request, pk):
    edit_user = get_object_or_404(User, pk=pk)
    if request.user == edit_user:
        messages.error(request, '❌ ไม่สามารถลบบัญชีตัวเองได้')
        return redirect('user_list')
    if request.method == 'POST':
        edit_user.delete()
        messages.success(request, 'ลบผู้ใช้เรียบร้อยแล้ว')
        return redirect('user_list')
    return render(request, 'clinic/confirm_delete.html', {'obj': edit_user, 'title': 'ลบผู้ใช้'})


# ==================== Calendar ====================
@login_required
def calendar_view(request):
    appointments = Appointment.objects.select_related('patient', 'doctor').all()
    try:
        if request.user.profile.role == 'doctor':
            appointments = appointments.filter(doctor__user=request.user)
    except Exception:
        pass
    return render(request, 'clinic/calendar/index.html', {'appointments': appointments})


# ==================== Profile ====================
@login_required
def profile_view(request):
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'update_profile':
            request.user.first_name = request.POST.get('first_name', '')
            request.user.last_name  = request.POST.get('last_name', '')
            request.user.email      = request.POST.get('email', '')
            request.user.save()
            messages.success(request, '✅ อัปเดตข้อมูลส่วนตัวเรียบร้อยแล้ว')
        elif action == 'change_password':
            old_pw = request.POST.get('old_password')
            new1   = request.POST.get('new_password1')
            new2   = request.POST.get('new_password2')
            if not request.user.check_password(old_pw):
                messages.error(request, '❌ รหัสผ่านปัจจุบันไม่ถูกต้อง')
            elif new1 != new2:
                messages.error(request, '❌ รหัสผ่านใหม่ไม่ตรงกัน')
            elif len(new1) < 6:
                messages.error(request, '❌ รหัสผ่านต้องมีอย่างน้อย 6 ตัวอักษร')
            else:
                request.user.set_password(new1)
                request.user.save()
                update_session_auth_hash(request, request.user)
                messages.success(request, '✅ เปลี่ยนรหัสผ่านเรียบร้อยแล้ว')
        return redirect('profile')
    return render(request, 'clinic/auth/profile.html')


# ==================== Report ====================
@login_required
def report_view(request):
    today = date.today()

    # 30-day appointment trend
    month_labels, month_counts = [], []
    for i in range(29, -1, -1):
        d = today - timedelta(days=i)
        month_labels.append(f'"{d.strftime("%d/%m")}"')
        month_counts.append(Appointment.objects.filter(date=d).count())

    # Gender distribution
    gender_map = {'M': 'ชาย', 'F': 'หญิง', 'O': 'อื่นๆ'}
    gender_data   = Patient.objects.values('gender').annotate(count=Count('gender'))
    gender_labels = [f'"{gender_map.get(g["gender"], g["gender"])}"' for g in gender_data]
    gender_counts = [g['count'] for g in gender_data]

    # Appointment status
    status_map    = {'pending': 'รอยืนยัน', 'confirmed': 'ยืนยันแล้ว', 'completed': 'รับบริการแล้ว', 'cancelled': 'ยกเลิก'}
    status_data   = Appointment.objects.values('status').annotate(count=Count('status'))
    status_labels = [f'"{status_map.get(s["status"], s["status"])}"' for s in status_data]
    status_counts = [s['count'] for s in status_data]

    # Top 5 doctors by appointments
    top_doctors = Doctor.objects.annotate(appt_count=Count('appointments')).order_by('-appt_count')[:5]
    max_count   = top_doctors[0].appt_count if top_doctors else 1
    for d in top_doctors:
        d.appt_count_pct = int(d.appt_count / max_count * 100) if max_count else 0

    context = {
        'total_patients':     Patient.objects.count(),
        'total_appointments': Appointment.objects.count(),
        'total_records':      MedicalRecord.objects.count(),
        'low_medicines':      Medicine.objects.filter(quantity__lte=10).count(),
        'month_labels':       '[' + ','.join(month_labels) + ']',
        'month_counts':       month_counts,
        'gender_labels':      '[' + ','.join(gender_labels) + ']',
        'gender_counts':      gender_counts,
        'status_labels':      '[' + ','.join(status_labels) + ']',
        'status_counts':      status_counts,
        'top_doctors':        top_doctors,
    }
    return render(request, 'clinic/report/index.html', context)


# ==================== Export CSV ====================
@login_required
def export_patients_csv(request):
    response = HttpResponse(content_type='text/csv; charset=utf-8-sig')
    response['Content-Disposition'] = 'attachment; filename="patients.csv"'
    writer = csv.writer(response)
    writer.writerow(['ชื่อ', 'นามสกุล', 'เลขบัตรประชาชน', 'เพศ', 'หมู่เลือด', 'เบอร์โทร', 'อีเมล', 'วันเกิด', 'แพ้ยา'])
    for p in Patient.objects.all():
        writer.writerow([p.first_name, p.last_name, p.id_card, p.get_gender_display(),
                         p.blood_type, p.phone, p.email, p.date_of_birth, p.allergy])
    return response


@login_required
def export_appointments_csv(request):
    response = HttpResponse(content_type='text/csv; charset=utf-8-sig')
    response['Content-Disposition'] = 'attachment; filename="appointments.csv"'
    writer = csv.writer(response)
    writer.writerow(['ผู้ป่วย', 'แพทย์', 'วันที่', 'เวลา', 'สถานะ', 'อาการ'])
    for a in Appointment.objects.select_related('patient', 'doctor').all():
        writer.writerow([str(a.patient), str(a.doctor), a.date, a.time,
                         a.get_status_display(), a.symptoms])
    return response


@login_required
def export_medicines_csv(request):
    response = HttpResponse(content_type='text/csv; charset=utf-8-sig')
    response['Content-Disposition'] = 'attachment; filename="medicines.csv"'
    writer = csv.writer(response)
    writer.writerow(['ชื่อยา', 'จำนวนคงเหลือ', 'หน่วย', 'จำนวนขั้นต่ำ', 'ราคา/หน่วย', 'วันหมดอายุ'])
    for m in Medicine.objects.all():
        writer.writerow([m.name, m.quantity, m.get_unit_display(),
                         m.min_quantity, m.price, m.expiry_date])
    return response