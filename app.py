# -*- coding: utf-8 -*-
"""Algerian Payroll Pro | Python 3.10+ | Tkinter | SQLite | FPDF | Matplotlib"""
import os
import sys
import csv
import shutil
import sqlite3
import calendar
import datetime
import tkinter as tk
from pathlib import Path
from tkinter import ttk, messagebox, filedialog

from fpdf import FPDF
import arabic_reshaper
from bidi.algorithm import get_display

import matplotlib
matplotlib.use("TkAgg")
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

APP_NAME = "نظام تسيير الأجور الاحترافي"
APP_VERSION = "2.2.0"

def data_dir():
    folder = Path(os.environ.get("APPDATA", Path.home())) / "AlgeriaPayroll"
    folder.mkdir(parents=True, exist_ok=True)
    return folder

DB_PATH = data_dir() / "payroll.db"

def resource_path(filename):
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    return base / filename

def pdf_text(text, lang):
    text = str(text) if text is not None else ""
    if lang == "AR":
        return get_display(arabic_reshaper.reshape(text))
    return text

# ============ EMPLOYEE COLUMN INDICES ============
C_ID = 0; C_NAME = 1; C_JOB = 2; C_HIRE = 3; C_SALARY = 4; C_ACTIVE = 5
C_BIRTH_DATE = 6; C_BIRTH_PLACE = 7; C_MARITAL = 8; C_CHILDREN = 9
C_ID_CARD = 10; C_SS = 11; C_PHONE = 12; C_HOURLY = 13; C_DAILY = 14
C_NAME_FR = 15; C_NAME_EN = 16; C_JOB_FR = 17; C_JOB_EN = 18
C_BPLACE_FR = 19; C_BPLACE_EN = 20; C_MARITAL_FR = 21; C_MARITAL_EN = 22
C_DISMISSED = 23

I18N = {
    "AR": {
        "title": "نظام تسيير الأجور - الجزائر", "employees": "العمال", "attendance": "الحضور والغياب",
        "entries": "المنح والاقتطاعات", "payroll": "حساب الرواتب", "settings": "الإعدادات",
        "add": "إضافة عامل", "edit": "تعديل", "delete": "تعطيل", "dismiss": "شطب عامل",
        "refresh": "تحديث", "id": "رقم العامل", "name": "الاسم واللقب", "job": "المنصب",
        "hire": "تاريخ التوظيف", "salary": "الأجر الأساسي (دج)", "active": "نشط",
        "dismissed": "مشطوب", "save": "حفظ", "cancel": "إلغاء", "month": "الشهر", "year": "السنة",
        "day": "اليوم", "status": "الحالة", "bonus": "منحة", "advance": "تسبيق",
        "deduction": "اقتطاع عام", "hourly_ded": "خصم بالساعة", "purchase": "خصم مشتريات",
        "lost": "خصم مبالغ مفقودة", "type": "النوع", "amount": "المبلغ (دج)", "hours": "عدد الساعات",
        "cnas": "خاضع لـ CNAS", "irg": "خاضع لـ IRG", "note": "ملاحظة",
        "record": "تسجيل", "calculate": "حساب الرواتب", "gross": "الأجر الخام",
        "cnas_emp": "CNAS العامل", "irg_amount": "IRG", "advances": "التسبيقات",
        "deductions": "اقتطاعات", "net": "الصافي للدفع", "cnas_company": "CNAS المؤسسة",
        "fnpos": "FNPOS", "cost": "التكلفة الإجمالية", "export": "تصدير CSV",
        "language": "اللغة", "worker_rate": "CNAS العامل %", "company_rate": "CNAS المؤسسة %",
        "fnpos_rate": "FNPOS %", "saved": "تم الحفظ بنجاح", "required": "يرجى ملء الحقول المطلوبة",
        "confirm_delete": "تعطيل العامل؟", "confirm_dismiss": "شطب العامل نهائياً؟",
        "select_employee": "اختر عاملاً أولاً", "backup": "نسخ احتياطي",
        "attendance_help": "افتراضي: حاضر — انقر مرتين على الخلية للتبديل",
        "tax_warning": "الحسابات تقديرية. يجب مراجعتها مع مختص.",
        "home": "الرئيسية", "dashboard": "لوحة القيادة", "welcome": "مرحباً بك",
        "total_employees": "إجمالي العمال", "active_employees": "العمال النشطون",
        "inactive_employees": "غير النشطين", "attendance_days": "أيام الحضور",
        "absence_days": "أيام الغياب", "net_payroll": "إجمالي الصافي",
        "no_data": "لا توجد بيانات", "close": "إغلاق", "invalid_date": "صيغة التاريخ غير صحيحة",
        "invalid_amount": "المبلغ غير صالح", "print_pdf": "طباعة كشف PDF", "payslip": "كشف الراتب",
        "pdf_saved": "تم حفظ ملفات الـ PDF بنجاح", "company_info": "معلومات المؤسسة",
        "manager_info": "معلومات المسير والدفع", "comp_name": "اسم المؤسسة", "comp_address": "العنوان",
        "comp_phone": "الهاتف", "comp_activity": "نوع النشاط", "comp_social": "مواقع التواصل",
        "manager": "اسم المسير", "paymaster": "المسؤول عن الدفع", "birth_date": "تاريخ الميلاد",
        "birth_place": "مكان الميلاد", "marital": "الحالة العائلية", "children": "عدد الأولاد",
        "id_card": "رقم بطاقة التعريف", "ss_number": "رقم الضمان الاجتماعي", "phone": "الهاتف",
        "hourly_rate": "أجرة الساعة", "daily_rate": "أجرة اليوم", "worked_days": "أيام العمل",
        "absence_deduction": "خصم الغياب", "signature": "توقيع المسؤول",
        "basic_info": "المعلومات الأساسية", "personal_info": "المعلومات الشخصية والاجتماعية",
        "salary_info": "تفاصيل الأجر", "rates": "النسب المئوية", "designation": "البيان",
        "base": "الأساس", "days": "أيام", "net_to_pay": "الصافي للدفع (Net à payer)",
        "daily_attendance": "نسب الحضور والغياب", "cumulative_payroll": "كتلة الأجور",
        "most_absent": "العمال الأكثر غياباً", "total_irg_paid": "إجمالي IRG",
        "total_cnas_paid": "إجمالي CNAS المؤسسة", "total_gross": "إجمالي الأجر الخام",
        "total_net": "إجمالي الصافي", "present_rate": "نسبة الحضور", "absent_rate": "نسبة الغياب",
        "emp_name": "اسم العامل", "attendance_overview": "نظرة عامة على الحضور والغياب",
        "payroll_breakdown": "تفصيل كتلة الأجور", "present": "حاضر", "absent": "غائب",
        "half_day": "نصف يوم", "quarter_day": "ربع يوم", "name_ar": "الاسم (عربي)",
        "name_fr": "الاسم (فرنسي)", "name_en": "الاسم (إنجليزي)", "job_ar": "المنصب (عربي)",
        "job_fr": "المنصب (فرنسي)", "job_en": "المنصب (إنجليزي)",
        "bplace_ar": "مكان الميلاد (عربي)", "bplace_fr": "مكان الميلاد (فرنسي)",
        "bplace_en": "مكان الميلاد (إنجليزي)", "marital_ar": "الحالة العائلية (عربي)",
        "marital_fr": "الحالة العائلية (فرنسي)", "marital_en": "الحالة العائلية (إنجليزي)",
        "multilingual_info": "المعلومات متعددة اللغات", "current_month": "الشهر الحالي",
    },
    "FR": {
        "title": "Gestion de paie - Algérie", "employees": "Employés", "attendance": "Présence",
        "entries": "Primes/Retenues", "payroll": "Paie", "settings": "Paramètres",
        "add": "Ajouter", "edit": "Modifier", "delete": "Désactiver", "dismiss": "Radier",
        "refresh": "Actualiser", "id": "Matricule", "name": "Nom", "job": "Poste",
        "hire": "Embauche", "salary": "Salaire Base", "active": "Actif", "dismissed": "Radié",
        "save": "Enregistrer", "cancel": "Annuler", "month": "Mois", "year": "Année",
        "day": "Jour", "status": "Statut", "bonus": "Prime", "advance": "Avance",
        "deduction": "Retenue générale", "hourly_ded": "Retenue horaire", "purchase": "Retenue achats",
        "lost": "Retenue sommes perdues", "type": "Type", "amount": "Montant", "hours": "Heures",
        "cnas": "Soumis CNAS", "irg": "Soumis IRG", "note": "Note", "record": "Enregistrer",
        "calculate": "Calculer", "gross": "Brut", "cnas_emp": "CNAS Salarié", "irg_amount": "IRG",
        "advances": "Avances", "deductions": "Retenues", "net": "Net", "cnas_company": "CNAS Employeur",
        "fnpos": "FNPOS", "cost": "Coût Total", "export": "Exporter CSV", "language": "Langue",
        "worker_rate": "CNAS Salarié %", "company_rate": "CNAS Employeur %", "fnpos_rate": "FNPOS %",
        "saved": "Enregistré", "required": "Champs requis", "confirm_delete": "Désactiver?",
        "confirm_dismiss": "Radier définitivement?", "select_employee": "Sélectionnez employé",
        "backup": "Sauvegarde", "attendance_help": "Défaut: présent — double-clic pour changer",
        "tax_warning": "Estimations.", "home": "Accueil", "dashboard": "Tableau de bord",
        "welcome": "Bienvenue", "total_employees": "Total Employés", "active_employees": "Actifs",
        "inactive_employees": "Inactifs", "attendance_days": "Jours Présence",
        "absence_days": "Jours Absence", "net_payroll": "Total Net", "no_data": "Aucune donnée",
        "close": "Fermer", "invalid_date": "Date invalide", "invalid_amount": "Montant invalide",
        "print_pdf": "Imprimer PDF", "payslip": "Bulletin de paie", "pdf_saved": "PDF Enregistré",
        "company_info": "Info Entreprise", "manager_info": "Info Gestion",
        "comp_name": "Nom Entreprise", "comp_address": "Adresse", "comp_phone": "Téléphone",
        "comp_activity": "Activité", "comp_social": "Réseaux Sociaux", "manager": "Gérant",
        "paymaster": "Responsable Paie", "birth_date": "Date Naissance", "birth_place": "Lieu Naissance",
        "marital": "Situation Familiale", "children": "Enfants", "id_card": "Carte Identité",
        "ss_number": "N° SS", "phone": "Téléphone", "hourly_rate": "Taux Horaire",
        "daily_rate": "Taux Journalier", "worked_days": "Jours Travaillés",
        "absence_deduction": "Retenue Absence", "signature": "Signature",
        "basic_info": "Infos de base", "personal_info": "Infos Personnelles",
        "salary_info": "Détails du salaire", "rates": "Taux", "designation": "Désignation",
        "base": "Base", "days": "Jours", "net_to_pay": "Net à payer",
        "daily_attendance": "Taux de Présence/Absence", "cumulative_payroll": "Masse Salariale",
        "most_absent": "Employés les plus absents", "total_irg_paid": "Total IRG",
        "total_cnas_paid": "Total CNAS Employeur", "total_gross": "Total Brut",
        "total_net": "Total Net", "present_rate": "Taux de présence", "absent_rate": "Taux d'absence",
        "emp_name": "Nom de l'employé", "attendance_overview": "Aperçu Présence/Absence",
        "payroll_breakdown": "Répartition de la masse salariale", "present": "Présent",
        "absent": "Absent", "half_day": "Demi-journée", "quarter_day": "Quart de journée",
        "name_ar": "Nom (Arabe)", "name_fr": "Nom (Français)", "name_en": "Nom (Anglais)",
        "job_ar": "Poste (Arabe)", "job_fr": "Poste (Français)", "job_en": "Poste (Anglais)",
        "bplace_ar": "Lieu Naissance (Arabe)", "bplace_fr": "Lieu Naissance (Français)",
        "bplace_en": "Lieu Naissance (Anglais)", "marital_ar": "Situation (Arabe)",
        "marital_fr": "Situation (Français)", "marital_en": "Situation (Anglais)",
        "multilingual_info": "Informations multilingues", "current_month": "Mois actuel",
    },
    "EN": {
        "title": "Payroll System", "employees": "Employees", "attendance": "Attendance",
        "entries": "Entries", "payroll": "Payroll", "settings": "Settings",
        "add": "Add", "edit": "Edit", "delete": "Deactivate", "dismiss": "Dismiss",
        "refresh": "Refresh", "id": "ID", "name": "Name", "job": "Job", "hire": "Hire Date",
        "salary": "Base Salary", "active": "Active", "dismissed": "Dismissed",
        "save": "Save", "cancel": "Cancel", "month": "Month", "year": "Year", "day": "Day",
        "status": "Status", "bonus": "Bonus", "advance": "Advance", "deduction": "General Deduction",
        "hourly_ded": "Hourly Deduction", "purchase": "Purchase Deduction", "lost": "Lost Amounts",
        "type": "Type", "amount": "Amount", "hours": "Hours", "cnas": "CNAS", "irg": "IRG",
        "note": "Note", "record": "Record", "calculate": "Calculate", "gross": "Gross",
        "cnas_emp": "CNAS Emp", "irg_amount": "IRG", "advances": "Advances",
        "deductions": "Deductions", "net": "Net Pay", "cnas_company": "CNAS Comp",
        "fnpos": "FNPOS", "cost": "Total Cost", "export": "Export CSV", "language": "Language",
        "worker_rate": "CNAS Worker %", "company_rate": "CNAS Comp %", "fnpos_rate": "FNPOS %",
        "saved": "Saved", "required": "Required fields missing", "confirm_delete": "Deactivate?",
        "confirm_dismiss": "Dismiss permanently?", "select_employee": "Select employee",
        "backup": "Backup", "attendance_help": "Default: present — double-click to toggle",
        "tax_warning": "Estimates only.", "home": "Home", "dashboard": "Dashboard",
        "welcome": "Welcome", "total_employees": "Total Employees", "active_employees": "Active",
        "inactive_employees": "Inactive", "attendance_days": "Attendance Days",
        "absence_days": "Absence Days", "net_payroll": "Total Net", "no_data": "No Data",
        "close": "Close", "invalid_date": "Invalid Date", "invalid_amount": "Invalid Amount",
        "print_pdf": "Print PDF", "payslip": "Payslip", "pdf_saved": "PDF Saved",
        "company_info": "Company Info", "manager_info": "Management Info",
        "comp_name": "Company Name", "comp_address": "Address", "comp_phone": "Phone",
        "comp_activity": "Activity", "comp_social": "Social Media", "manager": "Manager",
        "paymaster": "Paymaster", "birth_date": "Birth Date", "birth_place": "Birth Place",
        "marital": "Marital Status", "children": "Children", "id_card": "ID Card",
        "ss_number": "SS Number", "phone": "Phone", "hourly_rate": "Hourly Rate",
        "daily_rate": "Daily Rate", "worked_days": "Worked Days",
        "absence_deduction": "Absence Deduction", "signature": "Signature",
        "basic_info": "Basic Info", "personal_info": "Personal Info",
        "salary_info": "Salary Details", "rates": "Rates", "designation": "Designation",
        "base": "Base", "days": "Days", "net_to_pay": "Net to pay",
        "daily_attendance": "Attendance/Absence Rates", "cumulative_payroll": "Payroll Mass",
        "most_absent": "Most Absent", "total_irg_paid": "Total IRG",
        "total_cnas_paid": "Total Employer CNAS", "total_gross": "Total Gross",
        "total_net": "Total Net", "present_rate": "Present Rate", "absent_rate": "Absent Rate",
        "emp_name": "Employee Name", "attendance_overview": "Attendance Overview",
        "payroll_breakdown": "Payroll Breakdown", "present": "Present", "absent": "Absent",
        "half_day": "Half day", "quarter_day": "Quarter day", "name_ar": "Name (Arabic)",
        "name_fr": "Name (French)", "name_en": "Name (English)", "job_ar": "Job (Arabic)",
        "job_fr": "Job (French)", "job_en": "Job (English)", "bplace_ar": "Birth Place (Arabic)",
        "bplace_fr": "Birth Place (French)", "bplace_en": "Birth Place (English)",
        "marital_ar": "Marital (Arabic)", "marital_fr": "Marital (French)",
        "marital_en": "Marital (English)", "multilingual_info": "Multilingual Info",
        "current_month": "Current Month",
    }
}

def month_name(month, lang):
    names = {
        "AR": ["جانفي","فيفري","مارس","أفريل","ماي","جوان","جويلية","أوت","سبتمبر","أكتوبر","نوفمبر","ديسمبر"],
        "EN": list(calendar.month_name)[1:],
        "FR": ["Janvier","Février","Mars","Avril","Mai","Juin","Juillet","Août","Septembre","Octobre","Novembre","Décembre"]
    }
    return names[lang][month - 1]


class Store:
    def __init__(self):
        self.con = sqlite3.connect(DB_PATH)
        self.con.execute("PRAGMA foreign_keys=ON")
        self.init_db()

    def init_db(self):
        c = self.con.cursor()
        c.execute("""CREATE TABLE IF NOT EXISTS employees(
            id TEXT PRIMARY KEY, name TEXT NOT NULL, job TEXT, hire_date TEXT,
            base_salary REAL NOT NULL DEFAULT 0, active INTEGER NOT NULL DEFAULT 1)""")

        new_cols = [
            ("birth_date","TEXT"),("birth_place","TEXT"),("marital_status","TEXT"),
            ("children","INTEGER"),("id_card","TEXT"),("ss_number","TEXT"),("phone","TEXT"),
            ("hourly_rate","REAL"),("daily_rate","REAL"),
            ("name_fr","TEXT"),("name_en","TEXT"),("job_fr","TEXT"),("job_en","TEXT"),
            ("birth_place_fr","TEXT"),("birth_place_en","TEXT"),
            ("marital_fr","TEXT"),("marital_en","TEXT"),
            ("dismissed","INTEGER DEFAULT 0"),
        ]
        for col_name, col_type in new_cols:
            try:
                c.execute(f"ALTER TABLE employees ADD COLUMN {col_name} {col_type}")
            except sqlite3.OperationalError:
                pass

        c.execute("""CREATE TABLE IF NOT EXISTS attendance(
            id INTEGER PRIMARY KEY AUTOINCREMENT, employee_id TEXT NOT NULL, year INTEGER NOT NULL,
            month INTEGER NOT NULL, day INTEGER NOT NULL, value REAL NOT NULL,
            UNIQUE(employee_id,year,month,day), FOREIGN KEY(employee_id) REFERENCES employees(id))""")

        c.execute("""CREATE TABLE IF NOT EXISTS entries(
            id INTEGER PRIMARY KEY AUTOINCREMENT, employee_id TEXT NOT NULL, year INTEGER NOT NULL,
            month INTEGER NOT NULL, kind TEXT NOT NULL, label TEXT, amount REAL NOT NULL,
            subject_cnas INTEGER DEFAULT 0, subject_irg INTEGER DEFAULT 0, note TEXT,
            FOREIGN KEY(employee_id) REFERENCES employees(id))""")
        try:
            c.execute("ALTER TABLE entries ADD COLUMN hours REAL")
        except sqlite3.OperationalError:
            pass

        c.execute("CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY,value TEXT NOT NULL)")

        defaults = {
            "lang":"AR","cnas_worker":"9","cnas_company":"25","fnpos":"0.5","snmg":"24000",
            "comp_name":"اسم مؤسستك هنا","comp_address":"العنوان","comp_phone":"0555 55 55 55",
            "comp_activity":"النشاط التجاري","comp_social":"facebook.com/mycompany",
            "manager":"اسم المسير","paymaster":"اسم المسؤول عن الدفع"
        }
        for k,v in defaults.items():
            c.execute("INSERT OR IGNORE INTO settings VALUES(?,?)",(k,v))
        self.con.commit()

    def setting(self, key):
        row = self.con.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
        return row[0] if row else ""

    def set_setting(self, key, value):
        self.con.execute("INSERT OR REPLACE INTO settings VALUES(?,?)", (key, str(value)))
        self.con.commit()

    def employees(self, include_inactive=False):
        q = "SELECT * FROM employees"
        if not include_inactive:
            q += " WHERE active=1 AND (dismissed IS NULL OR dismissed=0)"
        return self.con.execute(q + " ORDER BY name").fetchall()

    def close(self):
        self.con.close()


def progressive_irg(taxable):
    amount = max(0.0, float(taxable))
    if amount <= 30000: return 0.0
    tax = 0.0
    remaining = amount
    brackets = [(20000,0.00),(20000,0.23),(40000,0.27),(80000,0.30),(160000,0.33)]
    for width, rate in brackets:
        part = min(remaining, width)
        tax += part * rate
        remaining -= part
        if remaining <= 0: break
    if remaining > 0: tax += remaining * 0.35
    reduction = min(1500.0, max(1000.0, tax * 0.40))
    result = max(0.0, tax - reduction)
    if 30000 < amount <= 35000:
        result = max(0.0, (tax - reduction) * (137/51) - (27925/8))
    return round(result, 2)


def pick_i18n(row, base, lang):
    """Return localized field with fallback to base"""
    idx_map = {
        "name": (C_NAME_FR, C_NAME_EN),
        "job": (C_JOB_FR, C_JOB_EN),
        "birth_place": (C_BPLACE_FR, C_BPLACE_EN),
        "marital": (C_MARITAL_FR, C_MARITAL_EN),
    }
    if base not in idx_map: return row[C_NAME] if base=="name" else ""
    fr_i, en_i = idx_map[base]
    base_i = {"name":C_NAME,"job":C_JOB,"birth_place":C_BIRTH_PLACE,"marital":C_MARITAL}[base]
    if lang == "FR" and row[fr_i]: return row[fr_i]
    if lang == "EN" and row[en_i]: return row[en_i]
    return row[base_i] or ""


class PayrollApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.store = Store()
        self.lang = self.store.setting("lang")
        if self.lang not in I18N: self.lang = "AR"

        self.title(I18N[self.lang]["title"])
        self.geometry("1400x900")
        self.minsize(1200, 800)

        self.bg_color = "#F1F5F9"
        self.sidebar_color = "#0F172A"
        self.accent_color = "#10B981"
        self.accent_hover = "#059669"
        self.card_bg = "#FFFFFF"

        self.configure(bg=self.bg_color)
        self.style = ttk.Style(self)
        try: self.style.theme_use("clam")
        except tk.TclError: pass

        self.style.configure(".", font=("Segoe UI", 10), background=self.bg_color)
        self.style.configure("Treeview", rowheight=32, font=("Segoe UI", 10), background="white", fieldbackground="white")
        self.style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"), background="#E2E8F0")
        self.style.configure("TButton", font=("Segoe UI", 10, "bold"), padding=6)
        self.style.configure("Accent.TButton", background=self.accent_color, foreground="white")
        self.style.map("Accent.TButton", background=[("active", self.accent_hover)])

        self.build()
        self.protocol("WM_DELETE_WINDOW", self.on_close)

    def t(self, key): return I18N[self.lang].get(key, key)

    def refresh_dashboard(self):
        curr = self.nb.index(self.nb.select())
        self.build()
        self.nb.select(curr)

    # ================== LOGO ==================
    def make_logo(self, parent):
        logo = tk.Frame(parent, bg=self.sidebar_color)
        canvas = tk.Canvas(logo, width=200, height=90, bg=self.sidebar_color, highlightthickness=0)
        # Circle with Y
        canvas.create_oval(15, 15, 75, 75, fill=self.accent_color, outline="")
        canvas.create_text(45, 45, text="Y", fill="white", font=("Segoe UI", 26, "bold"))
        # Text
        canvas.create_text(130, 32, text="Yassine", fill="white", font=("Segoe UI", 14, "bold"))
        canvas.create_text(130, 55, text="Rh&paie", fill=self.accent_color, font=("Segoe UI", 13, "bold"))
        canvas.pack(pady=10)
        return logo

    # ================== BUILD ==================
    def build(self):
        for w in self.winfo_children(): w.destroy()

        top = tk.Frame(self, bg="white", height=64, highlightbackground="#E2E8F0", highlightthickness=1)
        top.pack(fill="x"); top.pack_propagate(False)

        tk.Label(top, text=self.t("title"), font=("Segoe UI", 17, "bold"),
                 bg="white", fg=self.sidebar_color).pack(side="right", padx=20)

        self.lang_var = tk.StringVar(value=self.lang)
        lang_box = ttk.Combobox(top, textvariable=self.lang_var, values=["AR","EN","FR"], width=5, state="readonly")
        lang_box.pack(side="left", padx=10)
        lang_box.bind("<<ComboboxSelected>>", self.change_lang)
        tk.Label(top, text=self.t("language"), bg="white").pack(side="left")

        ttk.Button(top, text=self.t("backup"), command=self.backup).pack(side="left", padx=20)

        main = tk.Frame(self, bg=self.bg_color)
        main.pack(fill="both", expand=True)

        sidebar = tk.Frame(main, bg=self.sidebar_color, width=230)
        sidebar.pack(side="right", fill="y"); sidebar.pack_propagate(False)

        self.make_logo(sidebar)

        content = tk.Frame(main, bg=self.bg_color)
        content.pack(side="right", fill="both", expand=True, padx=15, pady=15)

        self.nb = ttk.Notebook(content)
        self.nb.pack(fill="both", expand=True)

        self.home_tab = tk.Frame(self.nb, bg="white")
        self.emp_tab = tk.Frame(self.nb, bg="white")
        self.att_tab = tk.Frame(self.nb, bg="white")
        self.entry_tab = tk.Frame(self.nb, bg="white")
        self.pay_tab = tk.Frame(self.nb, bg="white")
        self.settings_tab = tk.Frame(self.nb, bg="white")

        tabs = [
            (self.home_tab,"home"),(self.emp_tab,"employees"),(self.att_tab,"attendance"),
            (self.entry_tab,"entries"),(self.pay_tab,"payroll"),(self.settings_tab,"settings")
        ]
        for tab,key in tabs:
            self.nb.add(tab, text=self.t(key))

        for idx,(tab,key) in enumerate(tabs):
            btn = tk.Button(sidebar, text=self.t(key),
                command=lambda i=idx: self.nb.select(i),
                bg=self.sidebar_color, fg="#CBD5E1", activebackground=self.accent_color,
                activeforeground="white", relief="flat", font=("Segoe UI", 11, "bold"),
                anchor="e", padx=20, pady=15, cursor="hand2", borderwidth=0)
            btn.pack(fill="x")
            btn.bind("<Enter>", lambda e,b=btn: b.configure(bg="#1E293B"))
            btn.bind("<Leave>", lambda e,b=btn: b.configure(bg=self.sidebar_color))

        self.nb.bind("<<NotebookTabChanged>>", self._on_tab_change)

        self.build_home()
        self.build_employees()
        self.build_attendance()
        self.build_entries()
        self.build_payroll()
        self.build_settings()

    def _on_tab_change(self, e=None):
        idx = self.nb.index(self.nb.select())
        # Auto-recalc payroll when opening payroll tab
        if idx == 4 and hasattr(self, "calculate_payroll"):
            try: self.calculate_payroll(silent=True)
            except: pass
        # Auto-refresh attendance
        if idx == 2 and hasattr(self, "refresh_attendance_grid"):
            try: self.refresh_attendance_grid()
            except: pass

    # ================== HOME (REDESIGNED) ==================
    def build_home(self):
        today = datetime.date.today()
        m, y = today.month, today.year
        dim = calendar.monthrange(y, m)[1]

        title_f = tk.Frame(self.home_tab, bg="white")
        title_f.pack(fill="x", padx=20, pady=(15, 5))
        tk.Label(title_f, text=self.t("dashboard"), font=("Segoe UI", 22, "bold"),
                 bg="white", fg=self.sidebar_color).pack(side="right")
        tk.Label(title_f, text=f"{month_name(m,self.lang)} {y}", font=("Segoe UI", 12),
                 bg="white", fg="#64748B").pack(side="right", padx=20)

        active = self.store.employees()
        w_rate = float(self.store.setting("cnas_worker"))/100
        c_rate = float(self.store.setting("cnas_company"))/100

        # Compute monthly totals
        gross_total = cnas_worker_total = cnas_comp_total = irg_total = net_total = 0.0
        present_sum = absent_sum = half_sum = quarter_sum = 0.0
        for emp in active:
            eid = emp[C_ID]; sal = emp[C_SALARY]
            daily = emp[C_DAILY] if emp[C_DAILY] else (sal/dim)
            # Sum attendance
            rows = self.store.con.execute(
                "SELECT day,value FROM attendance WHERE employee_id=? AND year=? AND month=?",
                (eid, y, m)).fetchall()
            att_map = {r[0]: r[1] for r in rows}
            worked = 0.0
            for d in range(1, dim+1):
                v = att_map.get(d, 1.0)
                worked += v
                if v == 0: absent_sum += 1
                elif v == 0.5: half_sum += 1
                elif v == 0.25: quarter_sum += 1
                else: present_sum += 1
            absent_days = dim - worked
            base = sal - absent_days * daily
            entries = self.store.con.execute(
                "SELECT kind,amount,subject_cnas,subject_irg FROM entries WHERE employee_id=? AND year=? AND month=?",
                (eid, y, m)).fetchall()
            bonus_all = sum(a for k,a,c,i in entries if k=="bonus")
            bonus_cnas = sum(a for k,a,c,i in entries if k=="bonus" and c)
            bonus_irg = sum(a for k,a,c,i in entries if k=="bonus" and i)
            adv = sum(a for k,a,c,i in entries if k=="advance")
            ded = sum(a for k,a,c,i in entries if k in ("deduction","hourly_ded","purchase","lost"))
            gross = base + bonus_all
            cnas_e = (base + bonus_cnas) * w_rate
            irg = progressive_irg(max(0, base + bonus_irg - cnas_e))
            cnas_c = (base + bonus_cnas) * c_rate
            net = gross - cnas_e - irg - adv - ded
            gross_total += gross
            cnas_worker_total += cnas_e
            cnas_comp_total += cnas_c
            irg_total += irg
            net_total += net

        total_att = present_sum + absent_sum + half_sum + quarter_sum
        present_pct = (present_sum / total_att * 100) if total_att else 0
        absent_pct = ((absent_sum + half_sum*0.5 + quarter_sum*0.75) / total_att * 100) if total_att else 0

        # ===== TOP CARDS =====
        cards_f = tk.Frame(self.home_tab, bg="white")
        cards_f.pack(fill="x", padx=20, pady=10)

        cards = [
            (self.t("total_gross"), f"{gross_total:,.0f} DA", "#3B82F6", "📊"),
            (self.t("total_cnas_paid"), f"{cnas_comp_total:,.0f} DA", "#8B5CF6", "🏛️"),
            (self.t("total_irg_paid"), f"{irg_total:,.0f} DA", "#EF4444", "💰"),
            (self.t("total_net"), f"{net_total:,.0f} DA", "#10B981", "✅"),
        ]
        for i,(lbl,val,col,icon) in enumerate(cards):
            cards_f.grid_columnconfigure(i, weight=1)
            card = tk.Frame(cards_f, bg="white", highlightbackground="#E2E8F0", highlightthickness=1)
            card.grid(row=0, column=i, sticky="nsew", padx=8)
            tk.Frame(card, bg=col, height=5).pack(fill="x")
            tk.Label(card, text=icon, font=("Segoe UI", 20), bg="white").pack(pady=(12,0))
            tk.Label(card, text=val, font=("Segoe UI", 18, "bold"), bg="white", fg=col).pack(pady=(5,2))
            tk.Label(card, text=lbl, font=("Segoe UI", 10, "bold"), bg="white", fg="#64748B").pack(pady=(0,15))

        # ===== MIDDLE: pie + bar =====
        mid_f = tk.Frame(self.home_tab, bg="white")
        mid_f.pack(fill="both", expand=True, padx=20, pady=10)
        mid_f.grid_columnconfigure(0, weight=1)
        mid_f.grid_columnconfigure(1, weight=2)
        mid_f.grid_rowconfigure(0, weight=1)

        # Pie chart - attendance
        pie_f = tk.Frame(mid_f, bg="white", highlightbackground="#E2E8F0", highlightthickness=1)
        pie_f.grid(row=0, column=0, sticky="nsew", padx=8)

        fig1 = Figure(figsize=(4.5, 4), dpi=100); fig1.patch.set_facecolor("white")
        ax1 = fig1.add_subplot(111)
        sizes = [present_sum, absent_sum + half_sum*0.5 + quarter_sum*0.75]
        labels = [f"{self.t('present')}\n{present_pct:.1f}%", f"{self.t('absent')}\n{absent_pct:.1f}%"]
        colors = ["#10B981", "#EF4444"]
        if sum(sizes) > 0:
            ax1.pie(sizes, labels=labels, colors=colors, autopct="",
                    startangle=90, textprops={"fontsize":10,"weight":"bold"})
            ax1.add_artist(plt_circle := __import__("matplotlib").patches.Circle((0,0),0.70,fc="white"))
        ax1.set_title(self.t("attendance_overview"), fontsize=12, fontweight="bold")

        canvas1 = FigureCanvasTkAgg(fig1, master=pie_f); canvas1.draw()
        canvas1.get_tk_widget().pack(fill="both", expand=True, padx=5, pady=5)

        # Bar chart - payroll breakdown
        bar_f = tk.Frame(mid_f, bg="white", highlightbackground="#E2E8F0", highlightthickness=1)
        bar_f.grid(row=0, column=1, sticky="nsew", padx=8)

        fig2 = Figure(figsize=(7, 4), dpi=100); fig2.patch.set_facecolor("white")
        ax2 = fig2.add_subplot(111)
        cats = [self.t("gross"), "CNAS", "IRG", self.t("net")]
        vals = [gross_total, cnas_comp_total, irg_total, net_total]
        cols2 = ["#3B82F6", "#8B5CF6", "#EF4444", "#10B981"]
        bars = ax2.bar(cats, vals, color=cols2, alpha=0.85)
        for b, v in zip(bars, vals):
            ax2.text(b.get_x()+b.get_width()/2, b.get_height()+ (max(vals)*0.01 if vals else 1),
                     f"{v:,.0f}", ha="center", fontsize=9, fontweight="bold")
        ax2.set_title(self.t("payroll_breakdown"), fontsize=12, fontweight="bold")
        ax2.grid(axis="y", linestyle="--", alpha=0.4)
        fig2.autofmt_xdate(rotation=15) if False else None

        canvas2 = FigureCanvasTkAgg(fig2, master=bar_f); canvas2.draw()
        canvas2.get_tk_widget().pack(fill="both", expand=True, padx=5, pady=5)

        # ===== BOTTOM: most absent =====
        bot_f = tk.Frame(self.home_tab, bg="white", highlightbackground="#E2E8F0", highlightthickness=1)
        bot_f.pack(fill="x", padx=28, pady=(5, 15))
        tk.Label(bot_f, text=self.t("most_absent"), font=("Segoe UI", 13, "bold"),
                 bg="white", fg="#EF4444").pack(anchor="e", padx=10, pady=8)

        tv = ttk.Treeview(bot_f, columns=("name","days"), show="headings", height=4)
        tv.heading("name", text=self.t("emp_name"))
        tv.heading("days", text=self.t("absence_days"))
        tv.column("name", width=300, anchor="center")
        tv.column("days", width=120, anchor="center")
        q = """SELECT e.name, COUNT(a.id) as ad FROM attendance a
               JOIN employees e ON a.employee_id=e.id
               WHERE a.year=? AND a.month=? AND a.value=0 AND e.active=1
               GROUP BY a.employee_id ORDER BY ad DESC LIMIT 5"""
        for row in self.store.con.execute(q, (y, m)).fetchall():
            tv.insert("", "end", values=(row[0], row[1]))
        tv.pack(fill="x", padx=10, pady=(0, 10))

    # ================== EMPLOYEES ==================
    def tree(self, parent, cols, headings, widths=None):
        wrap = tk.Frame(parent, bg="white"); wrap.pack(fill="both", expand=True, pady=10)
        tv = ttk.Treeview(wrap, columns=cols, show="headings")
        for i,col in enumerate(cols):
            tv.heading(col, text=headings[i])
            tv.column(col, width=(widths[i] if widths else 120), anchor="center")
        sb = ttk.Scrollbar(wrap, orient="vertical", command=tv.yview)
        tv.configure(yscrollcommand=sb.set)
        tv.pack(side="left", fill="both", expand=True); sb.pack(side="right", fill="y")
        return tv

    def build_employees(self):
        bar = tk.Frame(self.emp_tab, bg="white")
        bar.pack(fill="x", pady=10, padx=10)
        ttk.Button(bar, text=self.t("add"), command=self.employee_dialog, style="Accent.TButton").pack(side="left", padx=5)
        ttk.Button(bar, text=self.t("edit"), command=self.edit_employee).pack(side="left", padx=5)
        ttk.Button(bar, text=self.t("delete"), command=self.deactivate_employee).pack(side="left", padx=5)
        ttk.Button(bar, text=self.t("dismiss"), command=self.dismiss_employee).pack(side="left", padx=5)
        ttk.Button(bar, text=self.t("refresh"), command=self.refresh_employees).pack(side="left", padx=5)

        self.emp_tree = self.tree(self.emp_tab,
            ("id","name","job","hire","salary","status"),
            [self.t("id"),self.t("name"),self.t("job"),self.t("hire"),self.t("salary"),self.t("status")],
            [100,250,150,120,150,100])
        self.refresh_employees()

    def refresh_employees(self):
        if not hasattr(self,"emp_tree"): return
        self.emp_tree.delete(*self.emp_tree.get_children())
        for row in self.store.employees(True):
            if row[C_DISMISSED]:
                status = self.t("dismissed")
            elif row[C_ACTIVE]:
                status = self.t("active")
            else:
                status = self.t("inactive_employees")
            self.emp_tree.insert("", "end", values=(
                row[C_ID], row[C_NAME], row[C_JOB] or "",
                row[C_HIRE] or "", f"{row[C_SALARY]:,.2f}", status))

    def employee_dialog(self, row=None):
        win = tk.Toplevel(self)
        win.title(self.t("edit") if row else self.t("add"))
        win.transient(self); win.grab_set()
        win.geometry("800x720"); win.configure(bg="white")

        # Basic info
        f1 = tk.LabelFrame(win, text=self.t("basic_info"), bg="white", font=("Segoe UI",10,"bold"))
        f1.pack(fill="x", padx=20, pady=8)
        basic_fields = [
            ("id", row[C_ID] if row else ""),
            ("hire", row[C_HIRE] if row else datetime.date.today().isoformat()),
            ("salary", row[C_SALARY] if row else ""),
            ("phone", row[C_PHONE] if row else ""),
            ("hourly_rate", row[C_HOURLY] if row else ""),
            ("daily_rate", row[C_DAILY] if row else ""),
        ]
        vars_ = {}
        for i,(k,v) in enumerate(basic_fields):
            tk.Label(f1, text=self.t(k), bg="white").grid(row=i//2, column=(i%2)*2, padx=10, pady=5, sticky="e")
            var = tk.StringVar(value=str(v) if v is not None else "")
            vars_[k] = var
            ttk.Entry(f1, textvariable=var, width=25).grid(row=i//2, column=(i%2)*2+1, padx=10, pady=5)

        # Multilingual notebook
        f2 = tk.LabelFrame(win, text=self.t("multilingual_info"), bg="white", font=("Segoe UI",10,"bold"))
        f2.pack(fill="x", padx=20, pady=8)
        ml_nb = ttk.Notebook(f2); ml_nb.pack(fill="x", padx=5, pady=5)
        tabs_info = [
            ("AR", [("name_ar", C_NAME), ("job_ar", C_JOB), ("bplace_ar", C_BIRTH_PLACE), ("marital_ar", C_MARITAL)]),
            ("FR", [("name_fr", C_NAME_FR), ("job_fr", C_JOB_FR), ("bplace_fr", C_BPLACE_FR), ("marital_fr", C_MARITAL_FR)]),
            ("EN", [("name_en", C_NAME_EN), ("job_en", C_JOB_EN), ("bplace_en", C_BPLACE_EN), ("marital_en", C_MARITAL_EN)]),
        ]
        for lang_code, fields in tabs_info:
            tabf = tk.Frame(ml_nb, bg="white"); ml_nb.add(tabf, text=lang_code)
            for i,(key,colidx) in enumerate(fields):
                tk.Label(tabf, text=self.t(key), bg="white").grid(row=i//2, column=(i%2)*2, padx=8, pady=5, sticky="e")
                val = row[colidx] if row else ""
                var = tk.StringVar(value=str(val) if val else "")
                vars_[key] = var
                ttk.Entry(tabf, textvariable=var, width=22).grid(row=i//2, column=(i%2)*2+1, padx=8, pady=5)

        # Personal
        f3 = tk.LabelFrame(win, text=self.t("personal_info"), bg="white", font=("Segoe UI",10,"bold"))
        f3.pack(fill="x", padx=20, pady=8)
        p_fields = [
            ("birth_date", row[C_BIRTH_DATE] if row else ""),
            ("children", row[C_CHILDREN] if row else ""),
            ("id_card", row[C_ID_CARD] if row else ""),
            ("ss_number", row[C_SS] if row else ""),
        ]
        for i,(k,v) in enumerate(p_fields):
            tk.Label(f3, text=self.t(k), bg="white").grid(row=i//2, column=(i%2)*2, padx=10, pady=5, sticky="e")
            var = tk.StringVar(value=str(v) if v else "")
            vars_[k] = var
            ttk.Entry(f3, textvariable=var, width=25).grid(row=i//2, column=(i%2)*2+1, padx=10, pady=5)

        def save():
            try:
                eid = vars_["id"].get().strip()
                if not eid: raise ValueError("ID required")
                name_ar = vars_["name_ar"].get().strip()
                name_fr = vars_["name_fr"].get().strip()
                name_en = vars_["name_en"].get().strip()
                name = name_ar or name_fr or name_en
                if not name: raise ValueError("Name required")
                salary = float(vars_["salary"].get() or 0)
                hourly = float(vars_["hourly_rate"].get()) if vars_["hourly_rate"].get() else None
                daily = float(vars_["daily_rate"].get()) if vars_["daily_rate"].get() else None
                children = int(vars_["children"].get() or 0)
                with self.store.con:
                    if row:
                        self.store.con.execute("""UPDATE employees SET name=?, job=?, hire_date=?, base_salary=?,
                            birth_date=?, birth_place=?, marital_status=?, children=?, id_card=?, ss_number=?, phone=?,
                            hourly_rate=?, daily_rate=?, name_fr=?, name_en=?, job_fr=?, job_en=?,
                            birth_place_fr=?, birth_place_en=?, marital_fr=?, marital_en=? WHERE id=?""",
                            (name, vars_["job_ar"].get() or None, vars_["hire"].get() or None, salary,
                             vars_["birth_date"].get() or None, vars_["bplace_ar"].get() or None,
                             vars_["marital_ar"].get() or None, children, vars_["id_card"].get() or None,
                             vars_["ss_number"].get() or None, vars_["phone"].get() or None,
                             hourly, daily,
                             name_fr or None, name_en or None,
                             vars_["job_fr"].get() or None, vars_["job_en"].get() or None,
                             vars_["bplace_fr"].get() or None, vars_["bplace_en"].get() or None,
                             vars_["marital_fr"].get() or None, vars_["marital_en"].get() or None,
                             row[C_ID]))
                    else:
                        self.store.con.execute("""INSERT INTO employees(id, name, job, hire_date, base_salary,
                            birth_date, birth_place, marital_status, children, id_card, ss_number, phone,
                            hourly_rate, daily_rate, name_fr, name_en, job_fr, job_en,
                            birth_place_fr, birth_place_en, marital_fr, marital_en, active)
                            VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,1)""",
                            (eid, name, vars_["job_ar"].get() or None, vars_["hire"].get() or None, salary,
                             vars_["birth_date"].get() or None, vars_["bplace_ar"].get() or None,
                             vars_["marital_ar"].get() or None, children, vars_["id_card"].get() or None,
                             vars_["ss_number"].get() or None, vars_["phone"].get() or None,
                             hourly, daily,
                             name_fr or None, name_en or None,
                             vars_["job_fr"].get() or None, vars_["job_en"].get() or None,
                             vars_["bplace_fr"].get() or None, vars_["bplace_en"].get() or None,
                             vars_["marital_fr"].get() or None, vars_["marital_en"].get() or None))
                win.destroy()
                self.refresh_employees()
                self.refresh_dashboard()
            except Exception as e:
                messagebox.showerror("Error", f"{self.t('required')}\n{e}")

        ttk.Button(win, text=self.t("save"), command=save, style="Accent.TButton").pack(pady=15)

    def selected_employee(self):
        sel = self.emp_tree.selection()
        if not sel: return None
        emp_id = self.emp_tree.item(sel[0], "values")[0]
        return self.store.con.execute("SELECT * FROM employees WHERE id=?", (emp_id,)).fetchone()

    def edit_employee(self):
        r = self.selected_employee()
        if not r: return messagebox.showinfo("", self.t("select_employee"))
        self.employee_dialog(r)

    def deactivate_employee(self):
        r = self.selected_employee()
        if not r: return messagebox.showinfo("", self.t("select_employee"))
        if messagebox.askyesno("", self.t("confirm_delete")):
            with self.store.con:
                self.store.con.execute("UPDATE employees SET active=0 WHERE id=?", (r[C_ID],))
            self.refresh_employees(); self.refresh_dashboard()

    def dismiss_employee(self):
        r = self.selected_employee()
        if not r: return messagebox.showinfo("", self.t("select_employee"))
        if messagebox.askyesno("", self.t("confirm_dismiss")):
            with self.store.con:
                self.store.con.execute("UPDATE employees SET dismissed=1, active=0 WHERE id=?", (r[C_ID],))
            self.refresh_employees(); self.refresh_dashboard()

    # ================== ATTENDANCE (GRID) ==================
    def build_attendance(self):
        tk.Label(self.att_tab, text=self.t("attendance_help"),
                 bg="white", fg="#EF4444", font=("Segoe UI",10)).pack(anchor="e", pady=5, padx=10)

        bar = tk.Frame(self.att_tab, bg="white"); bar.pack(fill="x", padx=10, pady=5)
        today = datetime.date.today()
        self.att_m = tk.StringVar(value=str(today.month))
        self.att_y = tk.StringVar(value=str(today.year))
        tk.Label(bar, text=self.t("month"), bg="white").pack(side="left")
        ttk.Entry(bar, textvariable=self.att_m, width=5).pack(side="left", padx=5)
        tk.Label(bar, text=self.t("year"), bg="white").pack(side="left")
        ttk.Entry(bar, textvariable=self.att_y, width=7).pack(side="left", padx=5)
        ttk.Button(bar, text=self.t("refresh"), command=self.refresh_attendance_grid).pack(side="left", padx=10)
        ttk.Button(bar, text=self.t("save"), command=self.save_attendance_grid, style="Accent.TButton").pack(side="left", padx=5)

        self.att_container = tk.Frame(self.att_tab, bg="white")
        self.att_container.pack(fill="both", expand=True, padx=10, pady=10)
        self.refresh_attendance_grid()

    def refresh_attendance_grid(self):
        for w in self.att_container.winfo_children(): w.destroy()
        try:
            m = int(self.att_m.get()); y = int(self.att_y.get())
            if not 1 <= m <= 12: raise ValueError
        except:
            return messagebox.showerror("Error", "Invalid month/year")

        dim = calendar.monthrange(y, m)[1]
        employees = self.store.employees()

        cols = ("name",) + tuple(str(d) for d in range(1, dim+1))
        heads = (self.t("emp_name"),) + tuple(str(d) for d in range(1, dim+1))
        widths = [180] + [38]*dim

        wrap = tk.Frame(self.att_container, bg="white"); wrap.pack(fill="both", expand=True)
        tv = ttk.Treeview(wrap, columns=cols, show="headings", height=20)
        for i,c in enumerate(cols):
            tv.heading(c, text=heads[i])
            tv.column(c, width=widths[i], anchor="center")
        hsb = ttk.Scrollbar(wrap, orient="horizontal", command=tv.xview)
        vsb = ttk.Scrollbar(wrap, orient="vertical", command=tv.yview)
        tv.configure(xscrollcommand=hsb.set, yscrollcommand=vsb.set)
        tv.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        wrap.grid_rowconfigure(0, weight=1); wrap.grid_columnconfigure(0, weight=1)

        # Build rows: default present (empty)
        display = {1:"", 0:"✗", 0.5:"½", 0.25:"¼"}
        num_back = {"":"1", "✗":"0", "½":"0.5", "¼":"0.25"}
        self.att_grid_state = {}  # (emp_id, day) -> display value

        for emp in employees:
            eid = emp[C_ID]
            rows = self.store.con.execute(
                "SELECT day,value FROM attendance WHERE employee_id=? AND year=? AND month=?",
                (eid, y, m)).fetchall()
            att_map = {r[0]: r[1] for r in rows}
            vals = [emp[C_NAME]]
            for d in range(1, dim+1):
                v = att_map.get(d, 1.0)
                dv = display.get(v, "")
                vals.append(dv)
                self.att_grid_state[(eid, d)] = dv
            tv.insert("", "end", iid=eid, values=vals)

        cycle = {"": "✗", "✗": "½", "½": "¼", "¼": ""}

        def on_double_click(event):
            region = tv.identify_region(event.x, event.y)
            if region != "cell": return
            row_id = tv.identify_row(event.y)
            col_id = tv.identify_column(event.x)
            if not row_id or not col_id: return
            try:
                col_idx = int(col_id[1:]) - 1  # 0-based
            except: return
            if col_idx == 0: return  # name column
            day = col_idx  # since col 0 is name, day = col_idx
            vals = list(tv.item(row_id, "values"))
            cur = vals[col_idx]
            new = cycle.get(cur, "")
            vals[col_idx] = new
            tv.item(row_id, values=vals)
            self.att_grid_state[(row_id, day)] = new

        tv.bind("<Double-1>", on_double_click)
        self.att_tree = tv

        # Legend
        legend = tk.Frame(self.att_container, bg="white"); legend.pack(fill="x", pady=5)
        tk.Label(legend, text=f"  {self.t('present')}: (فارغ)   |   {self.t('absent')}: ✗   |   {self.t('half_day')}: ½   |   {self.t('quarter_day')}: ¼",
                 bg="white", font=("Segoe UI",9), fg="#64748B").pack(anchor="e", padx=5)

    def save_attendance_grid(self):
        try:
            m = int(self.att_m.get()); y = int(self.att_y.get())
            if not 1 <= m <= 12: raise ValueError
        except:
            return messagebox.showerror("Error", "Invalid month/year")

        num_back = {"":1.0, "✗":0.0, "½":0.5, "¼":0.25}
        dim = calendar.monthrange(y, m)[1]
        with self.store.con:
            for (eid, day), dv in self.att_grid_state.items():
                val = num_back.get(dv, 1.0)
                self.store.con.execute(
                    """INSERT INTO attendance(employee_id,year,month,day,value) VALUES(?,?,?,?,?)
                       ON CONFLICT(employee_id,year,month,day) DO UPDATE SET value=excluded.value""",
                    (eid, y, m, day, val))
        messagebox.showinfo("", self.t("saved"))
        self.refresh_dashboard()

    # ================== ENTRIES ==================
    def build_entries(self):
        bar = tk.Frame(self.entry_tab, bg="white"); bar.pack(fill="x", padx=10, pady=10)
        employees = self.store.employees()
        self.entry_emp_var = tk.StringVar()
        self.entry_emp_combo = ttk.Combobox(bar, textvariable=self.entry_emp_var,
            values=[f"{e[C_ID]} | {e[C_NAME]}" for e in employees], width=40, state="readonly")
        self.entry_emp_combo.pack(side="left", padx=5)

        today = datetime.date.today()
        self.entry_m = tk.StringVar(value=str(today.month))
        self.entry_y = tk.StringVar(value=str(today.year))
        tk.Label(bar, text=self.t("month"), bg="white").pack(side="left")
        ttk.Entry(bar, textvariable=self.entry_m, width=4).pack(side="left", padx=3)
        tk.Label(bar, text=self.t("year"), bg="white").pack(side="left")
        ttk.Entry(bar, textvariable=self.entry_y, width=6).pack(side="left", padx=3)

        form = tk.Frame(self.entry_tab, bg="white"); form.pack(fill="x", padx=10, pady=10)
        self.entry_kind = tk.StringVar(value="bonus")
        self.entry_amount = tk.StringVar()
        self.entry_hours = tk.StringVar()
        self.entry_cnas = tk.IntVar(value=0)
        self.entry_irg = tk.IntVar(value=0)

        kind_labels = {
            "bonus": self.t("bonus"), "advance": self.t("advance"),
            "deduction": self.t("deduction"), "hourly_ded": self.t("hourly_ded"),
            "purchase": self.t("purchase"), "lost": self.t("lost"),
        }
        self.kind_display = kind_labels
        self.kind_reverse = {v:k for k,v in kind_labels.items()}
        self.entry_kind_display = tk.StringVar(value=kind_labels["bonus"])

        tk.Label(form, text=self.t("type"), bg="white").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        kind_cb = ttk.Combobox(form, textvariable=self.entry_kind_display,
            values=list(kind_labels.values()), state="readonly", width=20)
        kind_cb.grid(row=0, column=1, padx=5, pady=5)
        kind_cb.bind("<<ComboboxSelected>>", self._on_kind_change)

        tk.Label(form, text=self.t("hours"), bg="white").grid(row=0, column=2, padx=5, pady=5, sticky="e")
        self.hours_entry = ttk.Entry(form, textvariable=self.entry_hours, width=10)
        self.hours_entry.grid(row=0, column=3, padx=5, pady=5)

        tk.Label(form, text=self.t("amount"), bg="white").grid(row=1, column=0, padx=5, pady=5, sticky="e")
        self.amount_entry = ttk.Entry(form, textvariable=self.entry_amount, width=15)
        self.amount_entry.grid(row=1, column=1, padx=5, pady=5)
        ttk.Checkbutton(form, text=self.t("cnas"), variable=self.entry_cnas).grid(row=1, column=2)
        ttk.Checkbutton(form, text=self.t("irg"), variable=self.entry_irg).grid(row=1, column=3)

        ttk.Button(form, text=self.t("record"), command=self.save_entry,
                   style="Accent.TButton").grid(row=2, column=3, pady=10, sticky="e")

        self.entries_tree = self.tree(self.entry_tab,
            ("kind","amount","cnas","irg","date"),
            [self.t("type"),self.t("amount"),self.t("cnas"),self.t("irg"),self.t("month")],
            [150,150,100,100,120])

    def _on_kind_change(self, e=None):
        display = self.entry_kind_display.get()
        kind = self.kind_reverse.get(display, "bonus")
        if kind == "hourly_ded":
            self.hours_entry.configure(state="normal")
        else:
            self.hours_entry.configure(state="disabled")
            self.entry_hours.set("")

    def save_entry(self):
        try:
            eid_val = self.entry_emp_var.get()
            eid = eid_val.split(" | ")[0] if " | " in eid_val else ""
            if not eid: raise ValueError("Select employee")
            m = int(self.entry_m.get()); y = int(self.entry_y.get())
            kind = self.kind_reverse.get(self.entry_kind_display.get(), "bonus")

            if kind == "hourly_ded":
                hours = float(self.entry_hours.get() or 0)
                if hours <= 0: raise ValueError("Hours required")
                emp = self.store.con.execute("SELECT * FROM employees WHERE id=?", (eid,)).fetchone()
                daily = emp[C_DAILY] if emp[C_DAILY] else emp[C_SALARY] / 30
                amount = hours * (daily / 8)
                label = f"{hours}h × {daily/8:.2f}"
            else:
                amount = float(self.entry_amount.get() or 0)
                label = None

            if amount <= 0: raise ValueError("Amount must be > 0")

            with self.store.con:
                self.store.con.execute(
                    """INSERT INTO entries(employee_id,year,month,kind,label,amount,subject_cnas,subject_irg,hours)
                       VALUES(?,?,?,?,?,?,?,?,?)""",
                    (eid, y, m, kind, label, amount, self.entry_cnas.get(), self.entry_irg.get(),
                     float(self.entry_hours.get()) if kind=="hourly_ded" and self.entry_hours.get() else None))
            self.entry_amount.set(""); self.entry_hours.set("")
            self.refresh_entries_list()
            messagebox.showinfo("", self.t("saved"))
            self.refresh_dashboard()
        except Exception as e:
            messagebox.showerror("Error", f"{self.t('required')}\n{e}")

    def refresh_entries_list(self):
        if not hasattr(self, "entries_tree"): return
        self.entries_tree.delete(*self.entries_tree.get_children())
        try:
            eid_val = self.entry_emp_var.get()
            eid = eid_val.split(" | ")[0] if " | " in eid_val else ""
            m = int(self.entry_m.get()); y = int(self.entry_y.get())
            if not eid: return
            rows = self.store.con.execute(
                "SELECT kind,amount,subject_cnas,subject_irg,label FROM entries WHERE employee_id=? AND year=? AND month=?",
                (eid, y, m)).fetchall()
            for kind, amount, cnas, irg, label in rows:
                disp_kind = self.kind_display.get(kind, kind)
                self.entries_tree.insert("", "end", values=(
                    disp_kind, f"{amount:,.2f}",
                    "✓" if cnas else "", "✓" if irg else "",
                    f"{m}/{y}"))
        except: pass

    # ================== PAYROLL ==================
    def build_payroll(self):
        bar = tk.Frame(self.pay_tab, bg="white"); bar.pack(fill="x", padx=10, pady=10)
        today = datetime.date.today()
        self.pay_m = tk.StringVar(value=str(today.month))
        self.pay_y = tk.StringVar(value=str(today.year))

        tk.Label(bar, text=self.t("month"), bg="white").pack(side="left")
        ttk.Entry(bar, textvariable=self.pay_m, width=5).pack(side="left", padx=5)
        tk.Label(bar, text=self.t("year"), bg="white").pack(side="left")
        ttk.Entry(bar, textvariable=self.pay_y, width=7).pack(side="left", padx=5)

        ttk.Button(bar, text=self.t("calculate"), command=lambda: self.calculate_payroll(False),
                   style="Accent.TButton").pack(side="left", padx=10)
        ttk.Button(bar, text=self.t("print_pdf"), command=self.generate_payslip_pdf).pack(side="left", padx=5)
        ttk.Button(bar, text=self.t("export"), command=self.export_payroll).pack(side="left", padx=5)

        cols = ("id","name","worked","absent","gross","cnas","irg","advances","deductions","net")
        heads = [self.t("id"),self.t("name"),self.t("worked_days"),self.t("absence_days"),
                 self.t("gross"),self.t("cnas_emp"),self.t("irg_amount"),self.t("advances"),
                 self.t("deductions"),self.t("net")]
        self.pay_tree = self.tree(self.pay_tab, cols, heads, [80,180,90,90,110,100,90,100,100,110])
        self.pay_results = []

    def calculate_payroll(self, silent=False):
        try:
            m = int(self.pay_m.get()); y = int(self.pay_y.get())
            if not 1 <= m <= 12: raise ValueError
        except:
            if not silent: messagebox.showerror("Error", "Invalid month/year")
            return

        self.pay_tree.delete(*self.pay_tree.get_children())
        self.pay_results = []
        dim = calendar.monthrange(y, m)[1]
        w_rate = float(self.store.setting("cnas_worker")) / 100

        for emp in self.store.employees():
            eid = emp[C_ID]; name = emp[C_NAME]
            daily = emp[C_DAILY] if emp[C_DAILY] else (emp[C_SALARY]/dim)
            att = self.store.con.execute(
                "SELECT SUM(value) FROM attendance WHERE employee_id=? AND year=? AND month=?",
                (eid, y, m)).fetchone()[0]
            worked = float(att) if att is not None else dim
            absent = max(0, dim - worked)
            absence_ded = absent * daily
            base = emp[C_SALARY] - absence_ded

            entries = self.store.con.execute(
                "SELECT kind,amount,subject_cnas,subject_irg FROM entries WHERE employee_id=? AND year=? AND month=?",
                (eid, y, m)).fetchall()
            bonus_all = sum(a for k,a,c,i in entries if k=="bonus")
            bonus_cnas = sum(a for k,a,c,i in entries if k=="bonus" and c)
            bonus_irg = sum(a for k,a,c,i in entries if k=="bonus" and i)
            advances = sum(a for k,a,c,i in entries if k=="advance")
            deductions = sum(a for k,a,c,i in entries if k in ("deduction","hourly_ded","purchase","lost"))

            gross = base + bonus_all
            cnas = round((base + bonus_cnas) * w_rate, 2)
            irg = progressive_irg(max(0, base + bonus_irg - cnas))
            net = round(gross - cnas - irg - advances - deductions, 2)

            self.pay_results.append((eid, name, worked, absent, gross, cnas, irg, advances, deductions, net))
            self.pay_tree.insert("", "end", values=(
                eid, name, worked, absent, f"{gross:,.2f}", f"{cnas:,.2f}",
                f"{irg:,.2f}", f"{advances:,.2f}", f"{net:,.2f}"))

    def generate_payslip_pdf(self):
        if not self.pay_results: return messagebox.showinfo("", self.t("no_data"))
        path = filedialog.asksaveasfilename(defaultextension=".pdf",
            filetypes=[("PDF","*.pdf")], initialfile=f"Payslips_{self.pay_y.get()}_{self.pay_m.get()}.pdf")
        if not path: return

        try:
            pdf = FPDF()
            fp = resource_path("Amiri-Regular.ttf")
            if not os.path.exists(fp):
                return messagebox.showerror("Error", "Amiri-Regular.ttf missing")
            pdf.add_font("Amiri", "", fp)

            m = int(self.pay_m.get()); y = int(self.pay_y.get())
            m_name = month_name(m, self.lang)
            align = "R" if self.lang == "AR" else "L"

            comp_name = self.store.setting("comp_name")
            comp_addr = self.store.setting("comp_address")
            comp_phone = self.store.setting("comp_phone")
            comp_act = self.store.setting("comp_activity")
            manager = self.store.setting("manager")
            paymaster = self.store.setting("paymaster")

            for res in self.pay_results:
                eid, name, worked, absent, gross, cnas, irg, advances, deductions, net = res
                emp = self.store.con.execute("SELECT * FROM employees WHERE id=?", (eid,)).fetchone()

                # LOCALIZED FIELDS
                local_name = pick_i18n(emp, "name", self.lang)
                local_job = pick_i18n(emp, "job", self.lang)
                local_bplace = pick_i18n(emp, "birth_place", self.lang)
                local_marital = pick_i18n(emp, "marital", self.lang)

                pdf.add_page()
                pdf.set_font("Amiri", size=10)

                pdf.set_fill_color(240, 248, 255)
                pdf.rect(10, 10, 190, 30, "F")
                pdf.set_xy(10, 12)
                pdf.set_font("Amiri", size=16)
                pdf.cell(0, 8, txt=pdf_text(comp_name, self.lang), align="C", ln=True)
                pdf.set_font("Amiri", size=10)
                pdf.cell(0, 5, txt=pdf_text(f"{comp_addr} | {comp_phone} | {comp_act}", self.lang),
                         align="C", ln=True)

                pdf.ln(10)
                pdf.set_font("Amiri", size=18)
                pdf.cell(0, 10, txt=pdf_text(f"{self.t('payslip')} - {m_name} {y}", self.lang),
                         align="C", ln=True)
                pdf.ln(5)

                pdf.set_font("Amiri", size=11)
                col_w = 95
                pdf.cell(col_w, 8, txt=pdf_text(f"{self.t('id')}: {eid}", self.lang), align=align)
                pdf.cell(col_w, 8, txt=pdf_text(f"{self.t('name')}: {local_name}", self.lang),
                         align=align, ln=True)
                pdf.cell(col_w, 8, txt=pdf_text(f"{self.t('job')}: {local_job or ''}", self.lang), align=align)
                pdf.cell(col_w, 8, txt=pdf_text(f"{self.t('ss_number')}: {emp[C_SS] or ''}", self.lang),
                         align=align, ln=True)
                pdf.cell(col_w, 8, txt=pdf_text(f"{self.t('hire')}: {emp[C_HIRE] or ''}", self.lang), align=align)
                pdf.cell(col_w, 8, txt=pdf_text(f"{self.t('marital')}: {local_marital or ''}", self.lang),
                         align=align, ln=True)
                pdf.ln(5)

                pdf.set_font("Amiri", size=11)
                pdf.set_fill_color(230, 230, 230)
                pdf.cell(100, 10, txt=pdf_text(self.t("designation"), self.lang), border=1, fill=True, align="C")
                pdf.cell(45, 10, txt=pdf_text(self.t("base"), self.lang), border=1, fill=True, align="C")
                pdf.cell(45, 10, txt=pdf_text(self.t("amount"), self.lang), border=1, fill=True, align="C", ln=True)

                def add_row(label, base, amount):
                    pdf.cell(100, 8, txt=pdf_text(label, self.lang), border=1, align=align)
                    pdf.cell(45, 8, txt=str(base), border=1, align="C")
                    pdf.cell(45, 8, txt=f"{amount:,.2f}", border=1, align="C", ln=True)

                daily_r = emp[C_DAILY] if emp[C_DAILY] else emp[C_SALARY]/30
                add_row(self.t("salary"), "", emp[C_SALARY])
                add_row(self.t("absence_deduction"), f"{absent} {self.t('days')}", -(absent*daily_r))
                bonus_amt = gross - (emp[C_SALARY] - absent*daily_r)
                if abs(bonus_amt) > 0.01:
                    add_row(self.t("bonus"), "", bonus_amt)
                add_row(self.t("cnas_emp"), "", -cnas)
                add_row(self.t("irg_amount"), "", -irg)
                if advances: add_row(self.t("advances"), "", -advances)
                if deductions: add_row(self.t("deductions"), "", -deductions)

                pdf.set_font("Amiri", size=13)
                pdf.set_fill_color(200, 240, 200)
                pdf.cell(145, 12, txt=pdf_text(self.t("net_to_pay"), self.lang), border=1, fill=True, align=align)
                pdf.cell(45, 12, txt=f"{net:,.2f} DA", border=1, fill=True, align="C", ln=True)

                pdf.ln(20)
                pdf.set_font("Amiri", size=12)
                pdf.cell(95, 10, txt=pdf_text(self.t("manager"), self.lang), align="C")
                pdf.cell(95, 10, txt=pdf_text(self.t("paymaster"), self.lang), align="C", ln=True)
                pdf.ln(10)
                pdf.cell(95, 10, txt=pdf_text(manager, self.lang), align="C")
                pdf.cell(95, 10, txt=pdf_text(paymaster, self.lang), align="C", ln=True)
                pdf.set_font("Amiri", size=9)
                pdf.cell(95, 10, txt=pdf_text(self.t("signature"), self.lang), align="C")
                pdf.cell(95, 10, txt=pdf_text(self.t("signature"), self.lang), align="C", ln=True)

            pdf.output(path)
            messagebox.showinfo("", self.t("pdf_saved"))
        except Exception as e:
            messagebox.showerror("Error", f"Failed: {e}")

    def export_payroll(self):
        if not self.pay_results: return messagebox.showinfo("", self.t("no_data"))
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV","*.csv")])
        if not path: return
        with open(path, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            w.writerow(["ID","Name","Worked","Absent","Gross","CNAS","IRG","Advances","Deductions","Net"])
            w.writerows(self.pay_results)
        messagebox.showinfo("", self.t("saved"))

    # ================== SETTINGS ==================
    def build_settings(self):
        sub = ttk.Notebook(self.settings_tab); sub.pack(fill="both", expand=True, padx=10, pady=10)

        cf = tk.Frame(sub, bg="white"); sub.add(cf, text=self.t("company_info"))
        self.comp_vars = {}
        for i,(k,label) in enumerate([("comp_name","comp_name"),("comp_address","comp_address"),
                                       ("comp_phone","comp_phone"),("comp_activity","comp_activity"),
                                       ("comp_social","comp_social"),("manager","manager")]):
            tk.Label(cf, text=self.t(label), bg="white").grid(row=i, column=0, padx=20, pady=10, sticky="e")
            v = tk.StringVar(value=self.store.setting(k)); self.comp_vars[k] = v
            ttk.Entry(cf, textvariable=v, width=40).grid(row=i, column=1, padx=20, pady=10)

        pf = tk.Frame(sub, bg="white"); sub.add(pf, text=self.t("manager_info"))
        self.pay_vars = {}
        tk.Label(pf, text=self.t("paymaster"), bg="white").grid(row=0, column=0, padx=20, pady=10, sticky="e")
        v = tk.StringVar(value=self.store.setting("paymaster")); self.pay_vars["paymaster"] = v
        ttk.Entry(pf, textvariable=v, width=40).grid(row=0, column=1, padx=20, pady=10)

        rf = tk.Frame(sub, bg="white"); sub.add(rf, text=self.t("rates"))
        self.rate_vars = {}
        for i,(k,label) in enumerate([("cnas_worker","worker_rate"),("cnas_company","company_rate"),
                                       ("fnpos","fnpos_rate")]):
            tk.Label(rf, text=self.t(label), bg="white").grid(row=i, column=0, padx=20, pady=10, sticky="e")
            v = tk.StringVar(value=self.store.setting(k)); self.rate_vars[k] = v
            ttk.Entry(rf, textvariable=v, width=15).grid(row=i, column=1, padx=20, pady=10)

        ttk.Button(self.settings_tab, text=self.t("save"), command=self.save_settings,
                   style="Accent.TButton").pack(pady=20)

    def save_settings(self):
        try:
            with self.store.con:
                for k,v in self.comp_vars.items(): self.store.set_setting(k, v.get())
                for k,v in self.pay_vars.items(): self.store.set_setting(k, v.get())
                for k,v in self.rate_vars.items(): self.store.set_setting(k, float(v.get()))
            messagebox.showinfo("", self.t("saved"))
            self.refresh_dashboard()
        except Exception as e:
            messagebox.showerror("Error", f"Invalid data: {e}")

    def change_lang(self, e=None):
        lang = self.lang_var.get()
        if lang not in I18N: return
        curr = self.nb.index(self.nb.select())
        self.lang = lang
        self.store.set_setting("lang", lang)
        self.build()
        self.nb.select(curr)

    def backup(self):
        path = filedialog.asksaveasfilename(defaultextension=".db",
            initialfile=f"backup_{datetime.date.today().isoformat()}.db")
        if not path: return
        try:
            shutil.copy2(DB_PATH, path)
            messagebox.showinfo("", self.t("saved"))
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def on_close(self):
        self.store.close(); self.destroy()


if __name__ == "__main__":
    PayrollApp().mainloop()
