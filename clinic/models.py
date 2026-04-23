from django.db import models
from django.contrib.auth.models import User


class UserProfile(models.Model):
    ROLE_CHOICES = [
        ('admin', 'Admin'),
        ('doctor', 'Doctor'),
        ('receptionist', 'Receptionist'),
        ('patient', 'Patient'),
    ]
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='receptionist')

    def __str__(self):
        return f'{self.user.get_full_name()} ({self.get_role_display()})'

    def is_admin(self):
        return self.role == 'admin'

    def is_doctor(self):
        return self.role == 'doctor'

    def is_receptionist(self):
        return self.role == 'receptionist'


class Patient(models.Model):
    BLOOD_TYPE_CHOICES = [
        ('A+', 'A+'), ('A-', 'A-'), ('B+', 'B+'), ('B-', 'B-'),
        ('O+', 'O+'), ('O-', 'O-'), ('AB+', 'AB+'), ('AB-', 'AB-'),
    ]
    first_name    = models.CharField(max_length=100, verbose_name='ชื่อ')
    last_name     = models.CharField(max_length=100, verbose_name='นามสกุล')
    date_of_birth = models.DateField(verbose_name='วันเกิด')
    gender        = models.CharField(max_length=10, choices=[('M', 'ชาย'), ('F', 'หญิง'), ('O', 'อื่นๆ')], verbose_name='เพศ')
    blood_type    = models.CharField(max_length=5, choices=BLOOD_TYPE_CHOICES, blank=True, verbose_name='หมู่เลือด')
    id_card       = models.CharField(max_length=13, unique=True, verbose_name='เลขบัตรประชาชน')
    phone         = models.CharField(max_length=20, verbose_name='เบอร์โทร')
    email         = models.EmailField(blank=True, verbose_name='อีเมล')
    address       = models.TextField(blank=True, verbose_name='ที่อยู่')
    photo         = models.ImageField(upload_to='patient_photos/', blank=True, null=True, verbose_name='รูปภาพ')
    allergy       = models.TextField(blank=True, verbose_name='ประวัติแพ้ยา')
    created_at    = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['last_name', 'first_name']

    def __str__(self):
        return f'{self.first_name} {self.last_name}'

    def get_full_name(self):
        return f'{self.first_name} {self.last_name}'


class Doctor(models.Model):
    SPECIALTY_CHOICES = [
        ('general', 'แพทย์ทั่วไป'),
        ('internal', 'อายุรกรรม'),
        ('pediatric', 'กุมารเวชกรรม'),
        ('surgery', 'ศัลยกรรม'),
        ('dental', 'ทันตกรรม'),
        ('eye', 'จักษุกรรม'),
    ]
    user       = models.OneToOneField(User, on_delete=models.CASCADE, related_name='doctor', null=True, blank=True)
    first_name = models.CharField(max_length=100, verbose_name='ชื่อ')
    last_name  = models.CharField(max_length=100, verbose_name='นามสกุล')
    specialty  = models.CharField(max_length=50, choices=SPECIALTY_CHOICES, verbose_name='ความเชี่ยวชาญ')
    phone      = models.CharField(max_length=20, verbose_name='เบอร์โทร')
    email      = models.EmailField(blank=True, verbose_name='อีเมล')
    license_no = models.CharField(max_length=50, verbose_name='เลขใบอนุญาต')

    class Meta:
        ordering = ['last_name', 'first_name']

    def __str__(self):
        return f'นพ./พญ. {self.first_name} {self.last_name} ({self.get_specialty_display()})'


class Appointment(models.Model):
    STATUS_CHOICES = [
        ('pending', 'รอการยืนยัน'),
        ('confirmed', 'ยืนยันแล้ว'),
        ('completed', 'รับบริการแล้ว'),
        ('cancelled', 'ยกเลิก'),
    ]
    patient    = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='appointments', verbose_name='ผู้ป่วย')
    doctor     = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name='appointments', verbose_name='แพทย์')
    date       = models.DateField(verbose_name='วันที่นัด')
    time       = models.TimeField(verbose_name='เวลา')
    status     = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name='สถานะ')
    symptoms   = models.TextField(blank=True, verbose_name='อาการ/เหตุผล')
    note       = models.TextField(blank=True, verbose_name='หมายเหตุ')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date', '-time']

    def __str__(self):
        return f'{self.patient} - {self.doctor} ({self.date})'


class MedicalRecord(models.Model):
    patient        = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='records', verbose_name='ผู้ป่วย')
    doctor         = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name='records', verbose_name='แพทย์')
    appointment    = models.OneToOneField(Appointment, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='นัดหมาย')
    visit_date     = models.DateField(verbose_name='วันที่รับบริการ')
    diagnosis      = models.TextField(verbose_name='การวินิจฉัย')
    treatment      = models.TextField(verbose_name='การรักษา')
    prescription   = models.TextField(blank=True, verbose_name='ใบสั่งยา')
    blood_pressure = models.CharField(max_length=20, blank=True, verbose_name='ความดันโลหิต')
    temperature    = models.DecimalField(max_digits=4, decimal_places=1, null=True, blank=True, verbose_name='อุณหภูมิ (°C)')
    weight         = models.DecimalField(max_digits=5, decimal_places=1, null=True, blank=True, verbose_name='น้ำหนัก (kg)')
    file           = models.FileField(upload_to='medical_files/', blank=True, null=True, verbose_name='ไฟล์ผล Lab / เอกสาร')
    next_visit     = models.DateField(null=True, blank=True, verbose_name='วันนัดครั้งต่อไป')
    created_at     = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-visit_date']

    def __str__(self):
        return f'{self.patient} - {self.visit_date}'


class Medicine(models.Model):
    UNIT_CHOICES = [
        ('tablet', 'เม็ด'),
        ('capsule', 'แคปซูล'),
        ('bottle', 'ขวด'),
        ('pack', 'ซอง'),
        ('tube', 'หลอด'),
        ('vial', 'ไวแอล'),
    ]
    name         = models.CharField(max_length=200, verbose_name='ชื่อยา')
    description  = models.TextField(blank=True, verbose_name='รายละเอียด')
    quantity     = models.IntegerField(default=0, verbose_name='จำนวนคงเหลือ')
    unit         = models.CharField(max_length=20, choices=UNIT_CHOICES, verbose_name='หน่วย')
    min_quantity = models.IntegerField(default=10, verbose_name='จำนวนขั้นต่ำ')
    price        = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='ราคา/หน่วย')
    expiry_date  = models.DateField(verbose_name='วันหมดอายุ')
    updated_at   = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name

    def is_low_stock(self):
        return self.quantity <= self.min_quantity


# ==================== NEW: Notification Model ====================
class Notification(models.Model):
    TYPE_CHOICES = [
        ('appointment', 'นัดหมาย'),
        ('low_stock', 'ยาใกล้หมด'),
        ('system', 'ระบบ'),
    ]
    user              = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    title             = models.CharField(max_length=200)
    message           = models.TextField()
    notification_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default='system')
    reference_id      = models.IntegerField(null=True, blank=True)  # pk ของ object ที่เกี่ยวข้อง
    is_read           = models.BooleanField(default=False)
    created_at        = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title

   