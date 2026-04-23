<h1 align="center">🏥 Clinic Management System</h1>

<p align="center">
  ระบบจัดการคลินิกแบบครบวงจร พัฒนาด้วย Django Framework
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white"/>
  <img src="https://img.shields.io/badge/Django-4.2+-092E20?style=for-the-badge&logo=django&logoColor=white"/>
  <img src="https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white"/>
  <img src="https://img.shields.io/badge/Pattern-MVT-FF6B35?style=for-the-badge"/>
</p>

<p align="center">
  <sub>วิชา ICT12367 — การพัฒนาเว็บแอปพลิเคชัน</sub>
</p>

---

## 📋 สารบัญ

- [ภาพรวมระบบ](#-ภาพรวมระบบ)
- [ฟีเจอร์](#-ฟีเจอร์)
- [โครงสร้างฐานข้อมูล](#️-โครงสร้างฐานข้อมูล)
- [โครงสร้างโปรเจ็กต์](#-โครงสร้างโปรเจ็กต์)
- [การติดตั้ง](#-การติดตั้ง)
- [Dependencies](#-dependencies)

---

## 🔍 ภาพรวมระบบ

ระบบจัดการคลินิกที่ครอบคลุมตั้งแต่การจัดการผู้ป่วย แพทย์ นัดหมาย บันทึกการรักษา
ไปจนถึงคลังยา พร้อมระบบแจ้งเตือนอัตโนมัติและการควบคุมสิทธิ์การเข้าถึงตามบทบาท

| บทบาท | สิทธิ์การใช้งาน |
|:------|:--------------|
| 🔴 **Admin** | เข้าถึงและจัดการทุกส่วนของระบบ รวมถึงบัญชีผู้ใช้ |
| 🟡 **Doctor** | ดูและจัดการนัดหมาย/บันทึกการรักษาเฉพาะของตนเอง |
| 🟢 **Receptionist** | จัดการข้อมูลผู้ป่วยและการนัดหมาย |

---

## ✨ ฟีเจอร์

### 👤 จัดการผู้ป่วย
- เพิ่ม / แก้ไข / ลบ ข้อมูลผู้ป่วย (มีหน้ายืนยันก่อนลบทุกครั้ง)
- แสดงรายการแบบ **Pagination** (10 รายการ/หน้า)
- **ค้นหาด้วย 4 เงื่อนไข**: ชื่อ-นามสกุล · เลขบัตรประชาชน · เพศ · หมู่เลือด
- หน้ารายละเอียดผู้ป่วย พร้อมประวัตินัดและประวัติการรักษา
- อัปโหลดรูปภาพผู้ป่วย
- Export PDF สรุปข้อมูลผู้ป่วย

### 🩺 จัดการแพทย์
- เพิ่ม / แก้ไข / ลบ ข้อมูลแพทย์
- ค้นหาด้วย ชื่อ / ความเชี่ยวชาญ
- รองรับ 6 ความเชี่ยวชาญ: แพทย์ทั่วไป · อายุรกรรม · กุมารเวชกรรม · ศัลยกรรม · ทันตกรรม · จักษุกรรม
- บันทึกเลขใบอนุญาตแพทย์

### 📅 นัดหมาย
- เพิ่ม / แก้ไข / ลบ การนัดหมาย
- จัดการสถานะ: `รอการยืนยัน` → `ยืนยันแล้ว` → `รับบริการแล้ว` / `ยกเลิก`
- **ค้นหาด้วย 3 เงื่อนไข**: ชื่อผู้ป่วย/แพทย์ · สถานะ · วันที่
- Doctor เห็นเฉพาะนัดหมายของตนเอง
- Export PDF ใบนัดหมาย

### 📋 บันทึกผลการรักษา
- เพิ่ม / แก้ไข / ลบ บันทึกการรักษา
- ค้นหาด้วย ชื่อผู้ป่วย / การวินิจฉัย
- บันทึก: การวินิจฉัย · การรักษา · ใบสั่งยา · ความดัน · อุณหภูมิ · น้ำหนัก
- อัปโหลดไฟล์ผล Lab / เอกสารแนบ
- กำหนดวันนัดครั้งต่อไป
- Export PDF บันทึกการรักษา

### 💊 คลังยา
- เพิ่ม / แก้ไข / ลบ ข้อมูลยา
- ค้นหาด้วยชื่อยา / กรองเฉพาะยาใกล้หมด
- ติดตามจำนวนคงเหลือ · ราคา · วันหมดอายุ · จำนวนขั้นต่ำ
- แจ้งเตือนอัตโนมัติเมื่อสต็อกต่ำกว่าที่กำหนด

### 🔔 การแจ้งเตือน
- แจ้งเตือนอัตโนมัติเมื่อ **ยาใกล้หมด** และมี **นัดหมายวันพรุ่งนี้**
- Badge แสดงจำนวนการแจ้งเตือนที่ยังไม่ได้อ่านบน Navbar
- อ่านทีละรายการ หรืออ่านทั้งหมดพร้อมกัน

### 🔍 การค้นหา
- **Live Search (AJAX)** — ค้นหาแบบ Real-time บน Navbar ไม่ต้อง reload หน้า
- **Global Search** — ค้นข้ามทุก module (ผู้ป่วย / แพทย์ / ยา) พร้อมกัน

### 📊 Dashboard
- สรุปสถิติ: จำนวนผู้ป่วย · แพทย์ · นัดวันนี้ · ยาใกล้หมด
- **กราฟแท่ง** สถิตินัดหมาย 7 วันย้อนหลัง (Chart.js)
- **กราฟวงกลม** สัดส่วนสถานะนัดหมาย
- ตารางนัดหมายวันนี้แบบ Real-time

### 👥 จัดการผู้ใช้งาน _(Admin เท่านั้น)_
- เพิ่ม / แก้ไข / ลบ บัญชีผู้ใช้
- กำหนด Role ให้แต่ละบัญชี
- ป้องกันการลบบัญชีตัวเอง

---

## 🗄️ โครงสร้างฐานข้อมูล

```
UserProfile ─── User (Django built-in)
Patient ──┐
Doctor ───┼──── Appointment
          └──── MedicalRecord
Medicine ─────── Notification
```

| Model | ฟิลด์สำคัญ | คำอธิบาย |
|:------|:----------|:---------|
| `UserProfile` | `role` | บทบาทผู้ใช้ (Admin / Doctor / Receptionist) |
| `Patient` | `id_card`, `blood_type`, `photo`, `allergy` | ข้อมูลผู้ป่วย พร้อมรูปภาพ |
| `Doctor` | `specialty`, `license_no` | ข้อมูลแพทย์และความเชี่ยวชาญ |
| `Appointment` | `patient`, `doctor`, `date`, `time`, `status` | การนัดหมาย |
| `MedicalRecord` | `diagnosis`, `treatment`, `prescription`, `file` | บันทึกการรักษา พร้อมไฟล์แนบ |
| `Medicine` | `quantity`, `min_quantity`, `price`, `expiry_date` | คลังยา |
| `Notification` | `notification_type`, `is_read`, `reference_id` | การแจ้งเตือนในระบบ |

---

## 📁 โครงสร้างโปรเจ็กต์

```
clinic_management-main/
│
├── manage.py
├── requirements.txt
├── README.md
├── db.sqlite3
│
├── clinic_management/              # Project configuration
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
│
└── clinic/                         # Main application (MVT)
    │
    ├── models.py                   # [M] Database Models — 7 tables
    ├── views.py                    # [V] Business Logic — 28+ endpoints
    ├── forms.py                    # Django ModelForms
    ├── urls.py                     # URL Routing
    ├── admin.py                    # Django Admin configuration
    ├── decorators.py               # Role-based access control
    ├── context_processors.py       # Global context (notification badge)
    │
    ├── static/clinic/
    │   ├── css/style.css
    │   ├── js/
    │   └── fonts/
    │       └── NotoSansThai-Regular.ttf
    │
    └── templates/clinic/           # [T] HTML Templates
        ├── base.html               # Base layout + Navbar + Sidebar
        ├── login.html
        ├── dashboard.html
        │
        ├── patient_list.html       # ─┐
        ├── patient_form.html       #  ├─ Patient module
        ├── patient_detail.html     # ─┘
        │
        ├── doctor_list.html        # ─┐
        ├── doctor_form.html        # ─┘ Doctor module
        │
        ├── appointment_list.html   # ─┐
        ├── appointment_form.html   # ─┘ Appointment module
        │
        ├── record_list.html        # ─┐
        ├── record_form.html        # ─┘ Medical Record module
        │
        ├── medicine_list.html      # ─┐
        ├── medicine_form.html      # ─┘ Medicine module
        │
        ├── notification_list.html  # Notification module
        ├── search.html             # Global search results
        ├── user_list.html          # ─┐
        ├── user_form.html          # ─┘ User Management module
        ├── confirm_delete.html     # Shared — ยืนยันก่อนลบ (ทุก module)
        │
        └── pdf/
            ├── patient_pdf.html
            ├── appointment_pdf.html
            └── record_pdf.html
```

---

## 🚀 การติดตั้ง

### ข้อกำหนดเบื้องต้น
- Python **3.10** หรือสูงกว่า
- pip

### ขั้นตอน

```bash
# 1. สร้าง Virtual Environment
python -m venv venv

# 2. เปิดใช้งาน (เลือกตามระบบปฏิบัติการ)
venv\Scripts\activate        # Windows
source venv/bin/activate     # macOS / Linux

# 3. ติดตั้ง dependencies
pip install -r requirements.txt

# 4. สร้างฐานข้อมูล
python manage.py makemigrations
python manage.py migrate

# 5. สร้างบัญชี Admin
python manage.py createsuperuser

# 6. เริ่มต้น Server
python manage.py runserver
```

### เข้าใช้งาน

| URL | คำอธิบาย |
|:----|:---------|
| `http://127.0.0.1:8000/` | ระบบหลัก |
| `http://127.0.0.1:8000/admin/` | Django Admin Panel |

---

## 📦 Dependencies

| Package | Version | การใช้งาน |
|:--------|:--------|:---------|
| `Django` | ≥ 4.2 | Web Framework หลัก (MVT Pattern) |
| `Pillow` | ≥ 10.0 | อัปโหลดและประมวลผลรูปภาพ |
| `xhtml2pdf` | latest | สร้างและ Export เอกสาร PDF |

---

<p align="center">
  พัฒนาโดยนักศึกษาสาขาวิชาเทคโนโลยีสารสนเทศและการสื่อสาร &nbsp;|&nbsp; วิชา ICT12367
</p>
