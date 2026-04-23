from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.models import User
from .models import Patient, Doctor, Appointment, MedicalRecord, Medicine, UserProfile


class LoginForm(AuthenticationForm):
    username = forms.CharField(
        label='ชื่อผู้ใช้',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'ชื่อผู้ใช้'})
    )
    password = forms.CharField(
        label='รหัสผ่าน',
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'รหัสผ่าน'})
    )


class PatientForm(forms.ModelForm):
    class Meta:
        model = Patient
        fields = ['first_name', 'last_name', 'date_of_birth', 'gender',
                  'blood_type', 'id_card', 'phone', 'email', 'address', 'photo', 'allergy']
        widgets = {
            'first_name':    forms.TextInput(attrs={'class': 'form-control'}),
            'last_name':     forms.TextInput(attrs={'class': 'form-control'}),
            'date_of_birth': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'gender':        forms.Select(attrs={'class': 'form-select'}),
            'blood_type':    forms.Select(attrs={'class': 'form-select'}),
            'id_card':       forms.TextInput(attrs={'class': 'form-control', 'maxlength': '13'}),
            'phone':         forms.TextInput(attrs={'class': 'form-control'}),
            'email':         forms.EmailInput(attrs={'class': 'form-control'}),
            'address':       forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'photo':         forms.FileInput(attrs={'class': 'form-control'}),
            'allergy':       forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }


class DoctorForm(forms.ModelForm):
    class Meta:
        model = Doctor
        fields = ['first_name', 'last_name', 'specialty', 'phone', 'email', 'license_no']
        widgets = {
            'first_name':  forms.TextInput(attrs={'class': 'form-control'}),
            'last_name':   forms.TextInput(attrs={'class': 'form-control'}),
            'specialty':   forms.Select(attrs={'class': 'form-select'}),
            'phone':       forms.TextInput(attrs={'class': 'form-control'}),
            'email':       forms.EmailInput(attrs={'class': 'form-control'}),
            'license_no':  forms.TextInput(attrs={'class': 'form-control'}),
        }


class AppointmentForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ['patient', 'doctor', 'date', 'time', 'status', 'symptoms', 'note']
        widgets = {
            'patient':  forms.Select(attrs={'class': 'form-select'}),
            'doctor':   forms.Select(attrs={'class': 'form-select'}),
            'date':     forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'time':     forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'status':   forms.Select(attrs={'class': 'form-select'}),
            'symptoms': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'note':     forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }


class MedicalRecordForm(forms.ModelForm):
    class Meta:
        model = MedicalRecord
        fields = ['patient', 'doctor', 'appointment', 'visit_date', 'diagnosis',
                  'treatment', 'prescription', 'blood_pressure', 'temperature',
                  'weight', 'file', 'next_visit']
        widgets = {
            'patient':        forms.Select(attrs={'class': 'form-select'}),
            'doctor':         forms.Select(attrs={'class': 'form-select'}),
            'appointment':    forms.Select(attrs={'class': 'form-select'}),
            'visit_date':     forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'diagnosis':      forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'treatment':      forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'prescription':   forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'blood_pressure': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'เช่น 120/80'}),
            'temperature':    forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1'}),
            'weight':         forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1'}),
            'file':           forms.FileInput(attrs={'class': 'form-control'}),
            'next_visit':     forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }


class MedicineForm(forms.ModelForm):
    class Meta:
        model = Medicine
        fields = ['name', 'description', 'quantity', 'unit', 'min_quantity', 'price', 'expiry_date']
        widgets = {
            'name':         forms.TextInput(attrs={'class': 'form-control'}),
            'description':  forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'quantity':     forms.NumberInput(attrs={'class': 'form-control'}),
            'unit':         forms.Select(attrs={'class': 'form-select'}),
            'min_quantity': forms.NumberInput(attrs={'class': 'form-control'}),
            'price':        forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'expiry_date':  forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }


class SearchForm(forms.Form):
    q = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'ค้นหา...'})
    )


# ==================== NEW: User Management Forms ====================
class UserForm(forms.ModelForm):
    password = forms.CharField(
        label='รหัสผ่าน',
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'รหัสผ่าน'})
    )
    first_name = forms.CharField(
        label='ชื่อ',
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    last_name = forms.CharField(
        label='นามสกุล',
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'password']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'email':    forms.EmailInput(attrs={'class': 'form-control'}),
        }
        labels = {
            'username': 'ชื่อผู้ใช้',
            'email':    'อีเมล',
        }


class UserProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ['role']
        widgets = {
            'role': forms.Select(attrs={'class': 'form-select'}),
        }
        labels = {
            'role': 'บทบาท',
        }