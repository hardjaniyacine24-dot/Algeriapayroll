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

# مكتبات الـ PDF والعربية
from fpdf import FPDF
import arabic_reshaper
from bidi.algorithm import get_display

# مكتبات الرسوم البيانية
import matplotlib
matplotlib.use("TkAgg")
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

APP_NAME = "نظام تسيير الأجور الاحترافي"
APP_VERSION = "2.1.1"

def data_dir():
    folder = Path(os.environ.get("APPDATA", Path.home())) / "AlgeriaPayroll"
    folder.mkdir(parents=True, exist_ok=True)
    return folder

DB_PATH = data_dir() / "payroll.db"

def resource_path(filename):
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    return base / filename

def pdf_text(text, lang):
    text = str(text)
    if lang == "AR":
        reshaped_text = arabic_reshaper.reshape(text)
        bidi_text = get_display(reshaped_text)
        return bidi_text
    return text

I18N = {
    "AR": {
        "title": "نظام تسيير الأجور - الجزائر", "employees": "العمال", "attendance": "الحضور والغياب",
        "entries": "المنح والاقتطاعات", "payroll": "حساب الرواتب", "settings": "الإعدادات",
        "add": "إضافة عامل", "edit": "تعديل", "delete": "تعطيل", "refresh": "تحديث",
        "id": "رقم العامل", "name": "الاسم واللقب", "job": "المنصب", "hire": "تاريخ التوظيف",
        "salary": "الأجر الأساسي (دج)", "active": "نشط", "save": "حفظ", "cancel": "إلغاء",
        "month": "الشهر", "year": "السنة", "day": "اليوم", "status": "الحالة",
        "bonus": "منحة", "advance": "تسبيق", "deduction": "اقتطاع", "type": "النوع",
        "amount": "المبلغ (دج)", "cnas": "خاضع لـ CNAS", "irg": "خاضع لـ IRG", "note": "ملاحظة",
        "record": "تسجيل", "calculate": "حساب الرواتب", "gross": "الأجر الخام",
        "cnas_emp": "CNAS العامل", "irg_amount": "IRG", "advances": "التسبيقات",
        "deductions": "اقتطاعات", "net": "الصافي للدفع", "cnas_company": "CNAS المؤسسة",
        "fnpos": "FNPOS", "cost": "التكلفة الإجمالية", "export": "تصدير CSV",
        "language": "اللغة", "worker_rate": "CNAS العامل %", "company_rate": "CNAS المؤسسة %",
        "fnpos_rate": "FNPOS %", "saved": "تم الحفظ بنجاح", "required": "يرجى ملء الحقول المطلوبة",
        "confirm_delete": "تعطيل العامل؟", "select_employee": "اختر عاملاً أولاً",
        "backup": "نسخ احتياطي", "attendance_help": "1: حضور، 0: غياب، 0.5: نصف يوم",
        "tax_warning": "الحسابات تقديرية. يجب مراجعتها مع مختص.",
        "home": "الرئيسية", "dashboard": "لوحة القيادة", "welcome": "مرحباً بك",
        "total_employees": "إجمالي العمال", "active_employees": "العمال النشطون",
        "inactive_employees": "غير النشطين", "attendance_days": "أيام الحضور",
        "absence_days": "أيام الغياب", "net_payroll": "إجمالي الصافي",
        "no_data": "لا توجد بيانات", "close": "إغلاق", "invalid_date": "صيغة التاريخ غير صحيحة", "invalid_amount": "المبلغ غير صالح",
        "print_pdf": "طباعة كشف PDF", "payslip": "كشف الراتب", "pdf_saved": "تم حفظ ملفات الـ PDF بنجاح",
        "company_info": "معلومات المؤسسة", "manager_info": "معلومات المسير والدفع",
        "comp_name": "اسم المؤسسة", "comp_address": "العنوان", "comp_phone": "الهاتف", "comp_activity": "نوع النشاط", 
        "comp_social": "مواقع التواصل", "manager": "اسم المسير", "paymaster": "المسؤول عن الدفع",
        "birth_date": "تاريخ الميلاد", "birth_place": "مكان الميلاد", "marital": "الحالة العائلية", 
        "children": "عدد الأولاد", "id_card": "رقم بطاقة التعريف", "ss_number": "رقم الضمان الاجتماعي", "phone": "الهاتف",
        "hourly_rate": "أجرة الساعة", "daily_rate": "أجرة اليوم", "worked_days": "أيام العمل", 
        "absence_deduction": "خصم الغياب", "signature": "توقيع المسؤول",
        "basic_info": "المعلومات الأساسية", "personal_info": "المعلومات الشخصية والاجتماعية", 
        "salary_info": "تفاصيل الأجر", "rates": "النسب المئوية", "designation": "البيان", 
        "base": "الأساس", "days": "أيام", "net_to_pay": "الصافي للدفع (Net à payer)",
        "daily_attendance": "نسب الحضور والغياب اليومية (%)", "cumulative_payroll": "كتلة الأجور التراكمية (دج)",
        "most_absent": "العمال الأكثر غياباً", "total_irg_paid": "إجمالي IRG للشهر", "total_cnas_paid": "إجمالي CNAS المؤسسة للشهر",
        "present_rate": "نسبة الحضور", "absent_rate": "نسبة الغياب", "emp_name": "اسم العامل"
    },
    "EN": {
        "title": "Payroll System", "employees": "Employees", "attendance": "Attendance",
        "entries": "Entries", "payroll": "Payroll", "settings": "Settings", "add": "Add", "edit": "Edit", "delete": "Deactivate", "refresh": "Refresh",
        "id": "ID", "name": "Name", "job": "Job", "hire": "Hire Date", "salary": "Base Salary", "active": "Active", 
        "save": "Save", "cancel": "Cancel", "month": "Month", "year": "Year", "day": "Day", "status": "Status",
        "bonus": "Bonus", "advance": "Advance", "deduction": "Deduction", "type": "Type", "amount": "Amount", "cnas": "CNAS", "irg": "IRG", "note": "Note",
        "record": "Record", "calculate": "Calculate", "gross": "Gross", "cnas_emp": "CNAS Emp", "irg_amount": "IRG", "advances": "Advances",
        "deductions": "Deductions", "net": "Net Pay", "cnas_company": "CNAS Comp", "fnpos": "FNPOS", "cost": "Total Cost", "export": "Export CSV",
        "language": "Language", "worker_rate": "CNAS Worker %", "company_rate": "CNAS Comp %", "fnpos_rate": "FNPOS %",
        "saved": "Saved", "required": "Required fields missing", "confirm_delete": "Deactivate?", "select_employee": "Select employee",
        "backup": "Backup", "attendance_help": "1 present, 0 absent", "tax_warning": "Estimates only.",
        "home": "Home", "dashboard": "Dashboard", "welcome": "Welcome", "total_employees": "Total Employees", "active_employees": "Active",
        "inactive_employees": "Inactive", "attendance_days": "Attendance Days", "absence_days": "Absence Days", "net_payroll": "Total Net",
        "no_data": "No Data", "close": "Close", "invalid_date": "Invalid Date", "invalid_amount": "Invalid Amount",
        "print_pdf": "Print PDF", "payslip": "Payslip", "pdf_saved": "PDF Saved",
        "company_info": "Company Info", "manager_info": "Management Info",
        "comp_name": "Company Name", "comp_address": "Address", "comp_phone": "Phone", "comp_activity": "Activity", 
        "comp_social": "Social Media", "manager": "Manager", "paymaster": "Paymaster",
        "birth_date": "Birth Date", "birth_place": "Birth Place", "marital": "Marital Status", 
        "children": "Children", "id_card": "ID Card", "ss_number": "SS Number", "phone": "Phone",
        "hourly_rate": "Hourly Rate", "daily_rate": "Daily Rate", "worked_days": "Worked Days", 
        "absence_deduction": "Absence Deduction", "signature": "Signature",
        "basic_info": "Basic Info", "personal_info": "Personal & Social Info", 
        "salary_info": "Salary Details", "rates": "Rates", "designation": "Designation", 
        "base": "Base", "days": "Days", "net_to_pay": "Net to pay",
        "daily_attendance": "Daily Attendance/Absence Rates (%)", "cumulative_payroll": "Cumulative Payroll Mass (DZD)",
        "most_absent": "Most Absent Employees", "total_irg_paid": "Total Monthly IRG", "total_cnas_paid": "Total Monthly Employer CNAS",
        "present_rate": "Present Rate", "absent_rate": "Absent Rate", "emp_name": "Employee Name"
    },
    "FR": {
        "title": "Gestion de paie", "employees": "Employés", "attendance": "Présence", "entries": "Primes/Retenues", "payroll": "Paie", "settings": "Paramètres",
        "add": "Ajouter", "edit": "Modifier", "delete": "Désactiver", "refresh": "Actualiser", "id": "Matricule", "name": "Nom", "job": "Poste", "hire": "Embauche", 
        "salary": "Salaire Base", "active": "Actif", "save": "Enregistrer", "cancel": "Annuler", "month": "Mois", "year": "Année", "day": "Jour", "status": "Statut",
        "bonus": "Prime", "advance": "Avance", "deduction": "Retenue", "type": "Type", "amount": "Montant", "cnas": "CNAS", "irg": "IRG", "note": "Note",
        "record": "Enregistrer", "calculate": "Calculer", "gross": "Brut", "cnas_emp": "CNAS Salarié", "irg_amount": "IRG", "advances": "Avances",
        "deductions": "Retenues", "net": "Net", "cnas_company": "CNAS Employeur", "fnpos": "FNPOS", "cost": "Coût Total", "export": "Exporter CSV",
        "language": "Langue", "worker_rate": "CNAS Salarié %", "company_rate": "CNAS Employeur %", "fnpos_rate": "FNPOS %",
        "saved": "Enregistré", "required": "Champs requis", "confirm_delete": "Désactiver?", "select_employee": "Sélectionnez employé",
        "backup": "Sauvegarde", "attendance_help": "1 présent, 0 absent", "tax_warning": "Estimations.",
        "home": "Accueil", "dashboard": "Tableau de bord", "welcome": "Bienvenue", "total_employees": "Total Employés", "active_employees": "Actifs",
        "inactive_employees": "Inactifs", "attendance_days": "Jours Présence", "absence_days": "Jours Absence", "net_payroll": "Total Net",
        "no_data": "Aucune donnée", "close": "Fermer", "invalid_date": "Date invalide", "invalid_amount": "Montant invalide",
        "print_pdf": "Imprimer PDF", "payslip": "Bulletin de paie", "pdf_saved": "PDF Enregistré",
        "company_info": "Info Entreprise", "manager_info": "Info Gestion",
        "comp_name": "Nom Entreprise", "comp_address": "Adresse", "comp_phone": "Téléphone", "comp_activity": "Activité", 
        "comp_social": "Réseaux Sociaux", "manager": "Gérant", "paymaster": "Responsable Paie",
        "birth_date": "Date Naissance", "birth_place": "Lieu Naissance", "marital": "Situation Familiale", 
        "children": "Enfants", "id_card": "Carte Identité", "ss_number": "N° SS", "phone": "Téléphone",
        "hourly_rate": "Taux Horaire", "daily_rate": "Taux Journalier", "worked_days": "Jours Travaillés", 
        "absence_deduction": "Retenue Absence", "signature": "Signature",
        "basic_info": "Infos de base", "personal_info": "Infos Personnelles", 
        "salary_info": "Détails du salaire", "rates": "Taux", "designation": "Désignation", 
        "base": "Base", "days": "Jours", "net_to_pay": "Net à payer",
        "daily_attendance": "Taux de Présence/Absence Quotidiens (%)", "cumulative_payroll": "Masse Salariale Cumulative (DZD)",
        "most_absent": "Employés les plus absents", "total_irg_paid": "Total IRG Mensuel", "total_cnas_paid": "Total CNAS Employeur Mensuel",
        "present_rate": "Taux de présence", "absent_rate": "Taux d'absence", "emp_name": "Nom de l'employé"
    }
}

def month_name(month, lang):
    names = {
        "AR": ["جانفي", "فيفري", "مارس", "أفريل", "ماي", "جوان", "جويلية", "أوت", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"],
        "EN": list(calendar.month_name)[1:],
        "FR": ["Janvier", "Février", "Mars", "Avril", "Mai", "Juin", "Juillet", "Août", "Septembre", "Octobre", "Novembre", "Décembre"]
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
            ("birth_date", "TEXT"), ("birth_place", "TEXT"), ("marital_status", "TEXT"),
            ("children", "INTEGER"), ("id_card", "TEXT"), ("ss_number", "TEXT"), ("phone", "TEXT"),
            ("hourly_rate", "REAL"), ("daily_rate", "REAL")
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
        c.execute("CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY,value TEXT NOT NULL)")
        
        defaults = {
            "lang": "AR", "cnas_worker": "9", "cnas_company": "25", "fnpos": "0.5", "snmg": "24000",
            "comp_name": "اسم مؤسستك هنا", "comp_address": "العنوان", "comp_phone": "0555 55 55 55",
            "comp_activity": "النشاط التجاري", "comp_social": "facebook.com/mycompany",
            "manager": "اسم المسير", "paymaster": "اسم المسؤول عن الدفع"
        }
        for key, value in defaults.items():
            c.execute("INSERT OR IGNORE INTO settings VALUES(?,?)", (key, value))
        self.con.commit()

    def setting(self, key):
        row = self.con.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
        return row[0] if row else ""

    def set_setting(self, key, value):
        self.con.execute("INSERT OR REPLACE INTO settings VALUES(?,?)", (key, str(value)))
        self.con.commit()

    def employees(self, include_inactive=False):
        query = "SELECT * FROM employees"
        if not include_inactive:
            query += " WHERE active=1"
        return self.con.execute(query + " ORDER BY name").fetchall()

    def close(self):
        self.con.close()

def progressive_irg(taxable):
    amount = max(0.0, float(taxable))
    if amount <= 30000: return 0.0
    tax = 0.0
    remaining = amount
    brackets = [(20000, 0.00), (20000, 0.23), (40000, 0.27), (80000, 0.30), (160000, 0.33)]
    for width, rate in brackets:
        part = min(remaining, width)
        tax += part * rate
        remaining -= part
        if remaining <= 0: break
    if remaining > 0: tax += remaining * 0.35
    reduction = min(1500.0, max(1000.0, tax * 0.40))
    result = max(0.0, tax - reduction)
    if 30000 < amount <= 35000:
        result = max(0.0, (tax - reduction) * (137 / 51) - (27925 / 8))
    return round(result, 2)

class PayrollApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.store = Store()
        self.lang = self.store.setting("lang")
        if self.lang not in I18N: self.lang = "AR"
        
        self.title(I18N[self.lang]["title"])
        self.geometry("1300x850") # تكبير النافذة قليلاً لاستيعاب الرسوم البيانية
        self.minsize(1100, 750)
        
        self.bg_color = "#F4F7F6"
        self.sidebar_color = "#1E293B"
        self.accent_color = "#10B981"
        
        self.configure(bg=self.bg_color)
        self.style = ttk.Style(self)
        try:
            self.style.theme_use("clam")
        except tk.TclError:
            pass
            
        self.style.configure(".", font=("Segoe UI", 10), background=self.bg_color)
        self.style.configure("Treeview", rowheight=30, font=("Segoe UI", 10), background="white", fieldbackground="white")
        self.style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"), background="#E2E8F0")
        self.style.configure("TButton", font=("Segoe UI", 10, "bold"), padding=5)
        self.style.configure("Accent.TButton", background=self.accent_color, foreground="white")
        self.style.map("Accent.TButton", background=[("active", "#059669")])
        
        self.build()
        self.protocol("WM_DELETE_WINDOW", self.on_close)

    def t(self, key):
        return I18N[self.lang].get(key, key)

    def refresh_dashboard(self):
        current_tab = self.nb.index(self.nb.select())
        self.build()
        self.nb.select(current_tab)

    def build(self):
        for widget in self.winfo_children():
            widget.destroy()

        top = tk.Frame(self, bg="white", height=60, highlightbackground="#E2E8F0", highlightthickness=1)
        top.pack(fill="x")
        top.pack_propagate(False)
        
        tk.Label(top, text=self.t("title"), font=("Segoe UI", 16, "bold"), bg="white", fg=self.sidebar_color).pack(side="right", padx=20)
        
        self.lang_var = tk.StringVar(value=self.lang)
        lang_box = ttk.Combobox(top, textvariable=self.lang_var, values=["AR", "EN", "FR"], width=5, state="readonly")
        lang_box.pack(side="left", padx=10)
        lang_box.bind("<<ComboboxSelected>>", self.change_lang)
        tk.Label(top, text=self.t("language"), bg="white").pack(side="left")
        
        ttk.Button(top, text=self.t("backup"), command=self.backup).pack(side="left", padx=20)

        main = tk.Frame(self, bg=self.bg_color)
        main.pack(fill="both", expand=True)
        
        sidebar = tk.Frame(main, bg=self.sidebar_color, width=220)
        sidebar.pack(side="right", fill="y")
        sidebar.pack_propagate(False)
        
        tk.Label(sidebar, text="Payroll Pro", bg=self.sidebar_color, fg="white", font=("Segoe UI", 18, "bold")).pack(pady=(30, 30))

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
            (self.home_tab, "home"), (self.emp_tab, "employees"), (self.att_tab, "attendance"),
            (self.entry_tab, "entries"), (self.pay_tab, "payroll"), (self.settings_tab, "settings")
        ]
        for tab, key in tabs:
            self.nb.add(tab, text=self.t(key))

        for index, (tab, key) in enumerate(tabs):
            btn = tk.Button(sidebar, text=self.t(key), command=lambda i=index: self.nb.select(i),
                      bg=self.sidebar_color, fg="#CBD5E1", activebackground=self.accent_color, activeforeground="white",
                      relief="flat", font=("Segoe UI", 11, "bold"), anchor="e", padx=20, pady=15, cursor="hand2")
            btn.pack(fill="x")
            btn.bind("<Enter>", lambda e, b=btn: b.configure(bg="#334155"))
            btn.bind("<Leave>", lambda e, b=btn: b.configure(bg=self.sidebar_color))

        self.build_home() # استدعاء لوحة التحكم الجديدة
        self.build_employees()
        self.build_attendance()
        self.build_entries()
        self.build_payroll()
        self.build_settings()

    # ==========================================
    # لوحة التحكم المتقدمة (Advanced Dashboard)
    # ==========================================
    def build_home(self):
        today = datetime.date.today()
        m, y = today.month, today.year
        days_in_month = calendar.monthrange(y, m)[1]
        
        # العنوان
        title_frame = tk.Frame(self.home_tab, bg="white")
        title_frame.pack(fill="x", padx=20, pady=(20, 10))
        tk.Label(title_frame, text=self.t("dashboard"), font=("Segoe UI", 20, "bold"), bg="white", fg=self.sidebar_color).pack(side="right")

        # 1. البطاقات الإحصائية العلوية
        stats_frame = tk.Frame(self.home_tab, bg="white")
        stats_frame.pack(fill="x", padx=20, pady=10)
        
        # حساب إحصائيات الشهر الحالي
        total_cnas_comp = 0
        total_irg = 0
        active_emps = self.store.employees()
        w_rate = float(self.store.setting("cnas_worker")) / 100
        c_rate = float(self.store.setting("cnas_company")) / 100
        
        for emp in active_emps:
            salary = emp[4]
            base = salary # تبسيط لحساب تقديري سريع
            cnas = base * w_rate
            irg = progressive_irg(max(0, base - cnas))
            total_cnas_comp += (base * c_rate)
            total_irg += irg

        cards = [
            (self.t("total_cnas_paid"), f"{total_cnas_comp:,.2f} DA", "#3B82F6"),
            (self.t("total_irg_paid"), f"{total_irg:,.2f} DA", "#EF4444"),
            (self.t("active_employees"), len(active_emps), "#10B981")
        ]
        
        for i, (label, val, color) in enumerate(cards):
            stats_frame.grid_columnconfigure(i, weight=1)
            card = tk.Frame(stats_frame, bg="white", highlightbackground="#E2E8F0", highlightthickness=1)
            card.grid(row=0, column=i, sticky="nsew", padx=10)
            tk.Frame(card, bg=color, height=5).pack(fill="x")
            tk.Label(card, text=str(val), font=("Segoe UI", 20, "bold"), bg="white", fg=color).pack(pady=(15, 5))
            tk.Label(card, text=label, font=("Segoe UI", 11, "bold"), bg="white", fg="#64748B").pack(pady=(0, 15))

        # 2. الرسوم البيانية (Matplotlib)
        charts_frame = tk.Frame(self.home_tab, bg="white")
        charts_frame.pack(fill="both", expand=True, padx=20, pady=10)
        charts_frame.grid_columnconfigure(0, weight=1)
        charts_frame.grid_columnconfigure(1, weight=1)
        charts_frame.grid_rowconfigure(0, weight=1)

        # --- الرسم البياني الأول: الحضور والغياب اليومي ---
        chart1_frame = tk.Frame(charts_frame, bg="white", highlightbackground="#E2E8F0", highlightthickness=1)
        chart1_frame.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
        
        fig1 = Figure(figsize=(5, 3), dpi=100)
        fig1.patch.set_facecolor('white')
        ax1 = fig1.add_subplot(111)
        
        days = list(range(1, days_in_month + 1))
        present_rates = []
        for d in days:
            att_sum = self.store.con.execute("SELECT SUM(value) FROM attendance WHERE year=? AND month=? AND day=?", (y, m, d)).fetchone()[0] or 0
            rate = (att_sum / len(active_emps) * 100) if active_emps else 0
            present_rates.append(rate)
        
        ax1.bar(days, present_rates, color='#10B981', alpha=0.7, label=self.t("present_rate"))
        ax1.plot(days, [100-r for r in present_rates], color='#EF4444', marker='o', linestyle='-', linewidth=1, markersize=3, label=self.t("absent_rate"))
        ax1.set_title(self.t("daily_attendance"), fontsize=10)
        ax1.set_ylim(0, 105)
        ax1.grid(axis='y', linestyle='--', alpha=0.5)
        ax1.legend(loc='upper right', fontsize=8)
        
        canvas1 = FigureCanvasTkAgg(fig1, master=chart1_frame)
        canvas1.draw()
        canvas1.get_tk_widget().pack(fill="both", expand=True, padx=5, pady=5)

        # --- الرسم البياني الثاني: كتلة الأجور التراكمية ---
        chart2_frame = tk.Frame(charts_frame, bg="white", highlightbackground="#E2E8F0", highlightthickness=1)
        chart2_frame.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        
        fig2 = Figure(figsize=(5, 3), dpi=100)
        fig2.patch.set_facecolor('white')
        ax2 = fig2.add_subplot(111)
        
        # حساب الأجر اليومي التقديري
        total_daily_base = sum(emp[4] for emp in active_emps) / days_in_month if active_emps else 0
        current_day = today.day if today.month == m and today.year == y else days_in_month
        
        cum_payroll = []
        running_total = 0
        for d in range(1, current_day + 1):
            running_total += total_daily_base
            cum_payroll.append(running_total)
            
        ax2.plot(range(1, current_day + 1), cum_payroll, color='#F59E0B', linewidth=2)
        ax2.fill_between(range(1, current_day + 1), cum_payroll, color='#F59E0B', alpha=0.2)
        ax2.set_title(self.t("cumulative_payroll"), fontsize=10)
        ax2.grid(axis='y', linestyle='--', alpha=0.5)
        
        canvas2 = FigureCanvasTkAgg(fig2, master=chart2_frame)
        canvas2.draw()
        canvas2.get_tk_widget().pack(fill="both", expand=True, padx=5, pady=5)

        # 3. جدول العمال الأكثر غياباً
        absent_frame = tk.Frame(self.home_tab, bg="white", highlightbackground="#E2E8F0", highlightthickness=1)
        absent_frame.pack(fill="x", padx=30, pady=(10, 20))
        tk.Label(absent_frame, text=self.t("most_absent"), font=("Segoe UI", 12, "bold"), bg="white", fg="#EF4444").pack(anchor="e", padx=10, pady=10)
        
        tv = ttk.Treeview(absent_frame, columns=("name", "days"), show="headings", height=4)
        tv.heading("name", text=self.t("emp_name"))
        tv.heading("days", text=self.t("absence_days"))
        tv.column("name", width=300, anchor="center")
        tv.column("days", width=100, anchor="center")
        
        query = """
            SELECT e.name, COUNT(a.id) as absent_days
            FROM attendance a
            JOIN employees e ON a.employee_id = e.id
            WHERE a.year = ? AND a.month = ? AND a.value = 0 AND e.active = 1
            GROUP BY a.employee_id ORDER BY absent_days DESC LIMIT 5
        """
        for row in self.store.con.execute(query, (y, m)).fetchall():
            tv.insert("", "end", values=(row[0], row[1]))
            
        tv.pack(fill="x", padx=10, pady=(0, 10))
        
        ttk.Button(self.home_tab, text=self.t("refresh"), command=self.refresh_dashboard).pack(anchor="e", padx=30, pady=10)

    # ==========================================
    # باقي الدوال (لم يتم تغييرها)
    # ==========================================
    def month_net_total(self, year, month):
        total = 0.0
        worker_rate = float(self.store.setting("cnas_worker")) / 100
        days_in_month = calendar.monthrange(year, month)[1]

        for emp in self.store.employees():
            eid, _name, _job, _hire, salary = emp[:5]
            salary = float(salary or 0)
            daily_rate = float(emp[14]) if len(emp) > 14 and emp[14] not in (None, "") else salary / days_in_month
            worked, absent, _ = self.monthly_attendance_totals(eid, year, month)
            base = max(0.0, salary - absent * daily_rate)
            entries = self.store.con.execute(
                "SELECT kind, amount, COALESCE(subject_cnas,0), COALESCE(subject_irg,0) "
                "FROM entries WHERE employee_id=? AND year=? AND month=?", (eid, year, month)
            ).fetchall()
            bonus = sum(float(a) for k, a, _sc, _si in entries if k == "bonus")
            bonus_cnas = sum(float(a) for k, a, sc, _si in entries if k == "bonus" and sc)
            bonus_irg = sum(float(a) for k, a, _sc, si in entries if k == "bonus" and si)
            advances = sum(float(a) for k, a, _sc, _si in entries if k == "advance")
            deductions = sum(float(a) for k, a, _sc, _si in entries if k in ("deduction", "purchase", "lost", "hourly_ded"))
            cnas = round((base + bonus_cnas) * worker_rate, 2)
            irg = progressive_irg(max(0.0, base + bonus_irg - cnas))
            total += base + bonus - cnas - irg - advances - deductions
        return round(total, 2)

    def tree(self, parent, cols, headings, widths=None):
        wrap = tk.Frame(parent, bg="white")
        wrap.pack(fill="both", expand=True, pady=10)
        tv = ttk.Treeview(wrap, columns=cols, show="headings")
        for index, col in enumerate(cols):
            tv.heading(col, text=headings[index])
            tv.column(col, width=(widths[index] if widths else 120), anchor="center")
        scrollbar = ttk.Scrollbar(wrap, orient="vertical", command=tv.yview)
        tv.configure(yscrollcommand=scrollbar.set)
        tv.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        return tv

    def build_employees(self):
        bar = tk.Frame(self.emp_tab, bg="white")
        bar.pack(fill="x", pady=10, padx=10)
        ttk.Button(bar, text=self.t("add"), command=self.employee_dialog, style="Accent.TButton").pack(side="left", padx=5)
        ttk.Button(bar, text=self.t("edit"), command=self.edit_employee).pack(side="left", padx=5)
        ttk.Button(bar, text=self.t("delete"), command=self.deactivate_employee).pack(side="left", padx=5)
        ttk.Button(bar, text=self.t("refresh"), command=self.refresh_employees).pack(side="left", padx=5)
        
        self.emp_tree = self.tree(self.emp_tab, ("id", "name", "job", "hire", "salary", "active"),
                                  [self.t("id"), self.t("name"), self.t("job"), self.t("hire"), self.t("salary"), self.t("active")],
                                  [100, 250, 150, 120, 150, 80])
        self.refresh_employees()

    def refresh_employees(self):
        if not hasattr(self, "emp_tree"): return
        self.emp_tree.delete(*self.emp_tree.get_children())
        for row in self.store.employees(True):
            self.emp_tree.insert("", "end", values=(row[0], row[1], row[2] or "", row[3] or "", f"{row[4]:,.2f}", self.t("active") if row[5] else "—"))

    def employee_dialog(self, row=None):
        win = tk.Toplevel(self)
        win.title(self.t("add") if not row else self.t("edit"))
        win.transient(self)
        win.grab_set()
        win.geometry("700x600")
        win.configure(bg="white")

        frame1 = tk.LabelFrame(win, text=self.t("basic_info"), bg="white", font=("Segoe UI", 10, "bold"))
        frame1.pack(fill="x", padx=20, pady=10)
        fields = [("id", row[0] if row else ""), ("name", row[1] if row else ""), ("job", row[2] if row else ""), ("hire", row[3] if row else datetime.date.today().isoformat()), ("salary", row[4] if row else ""), ("phone", row[12] if row else "")]
        variables = {}
        for i, (key, val) in enumerate(fields):
            tk.Label(frame1, text=self.t(key), bg="white").grid(row=i//2, column=(i%2)*2, padx=10, pady=5, sticky="e")
            var = tk.StringVar(value=str(val))
            variables[key] = var
            ttk.Entry(frame1, textvariable=var, width=25).grid(row=i//2, column=(i%2)*2+1, padx=10, pady=5)

        frame2 = tk.LabelFrame(win, text=self.t("personal_info"), bg="white", font=("Segoe UI", 10, "bold"))
        frame2.pack(fill="x", padx=20, pady=10)
        p_fields = [("birth_date", row[6] if row else ""), ("birth_place", row[7] if row else ""), ("marital", row[8] if row else ""), ("children", row[9] if row else ""), ("id_card", row[10] if row else ""), ("ss_number", row[11] if row else "")]
        for i, (key, val) in enumerate(p_fields):
            tk.Label(frame2, text=self.t(key), bg="white").grid(row=i//2, column=(i%2)*2, padx=10, pady=5, sticky="e")
            var = tk.StringVar(value=str(val))
            variables[key] = var
            ttk.Entry(frame2, textvariable=var, width=25).grid(row=i//2, column=(i%2)*2+1, padx=10, pady=5)

        frame3 = tk.LabelFrame(win, text=self.t("salary_info"), bg="white", font=("Segoe UI", 10, "bold"))
        frame3.pack(fill="x", padx=20, pady=10)
        r_fields = [("hourly_rate", row[13] if row else ""), ("daily_rate", row[14] if row else "")]
        for i, (key, val) in enumerate(r_fields):
            tk.Label(frame3, text=self.t(key), bg="white").grid(row=0, column=i*2, padx=10, pady=5, sticky="e")
            var = tk.StringVar(value=str(val) if val else "")
            variables[key] = var
            ttk.Entry(frame3, textvariable=var, width=15).grid(row=0, column=i*2+1, padx=10, pady=5)

        def save():
            try:
                emp_id = variables["id"].get().strip()
                name = variables["name"].get().strip()
                salary = float(variables["salary"].get())
                def get_val(k): return variables[k].get().strip() or None
                hourly = float(variables["hourly_rate"].get()) if variables["hourly_rate"].get() else None
                daily = float(variables["daily_rate"].get()) if variables["daily_rate"].get() else None
                children = int(variables["children"].get()) if variables["children"].get() else 0
                if not emp_id or not name: raise ValueError
                
                with self.store.con:
                    if row: 
                        self.store.con.execute("""UPDATE employees SET name=?, job=?, hire_date=?, base_salary=?, birth_date=?, birth_place=?, marital_status=?, children=?, id_card=?, ss_number=?, phone=?, hourly_rate=?, daily_rate=? WHERE id=?""",
                            (name, get_val("job"), get_val("hire"), salary, get_val("birth_date"), get_val("birth_place"), get_val("marital"), children, get_val("id_card"), get_val("ss_number"), get_val("phone"), hourly, daily, row[0]))
                    else: 
                        self.store.con.execute("""INSERT INTO employees(id, name, job, hire_date, base_salary, birth_date, birth_place, marital_status, children, id_card, ss_number, phone, hourly_rate, daily_rate) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                            (emp_id, name, get_val("job"), get_val("hire"), salary, get_val("birth_date"), get_val("birth_place"), get_val("marital"), children, get_val("id_card"), get_val("ss_number"), get_val("phone"), hourly, daily))
                win.destroy()
                self.refresh_employees()
                self.refresh_dashboard()
            except Exception as e:
                messagebox.showerror("Error", f"{self.t('required')}\n{str(e)}")

        ttk.Button(win, text=self.t("save"), command=save, style="Accent.TButton").pack(pady=20)

    def selected_employee(self):
        sel = self.emp_tree.selection()
        if not sel: return None
        return self.store.con.execute("SELECT * FROM employees WHERE id=?", (self.emp_tree.item(sel[0], "values")[0],)).fetchone()

    def edit_employee(self):
        row = self.selected_employee()
        if not row: return messagebox.showinfo("", self.t("select_employee"))
        self.employee_dialog(row)

    def deactivate_employee(self):
        row = self.selected_employee()
        if not row: return messagebox.showinfo("", self.t("select_employee"))
        if messagebox.askyesno("", self.t("confirm_delete")):
            with self.store.con:
                self.store.con.execute("UPDATE employees SET active=0 WHERE id=?", (row[0],))
            self.refresh_employees()
            self.refresh_dashboard()

    def selectors(self, parent):
        bar = tk.Frame(parent, bg="white")
        bar.pack(fill="x", pady=10, padx=10)
        emps = self.store.employees()
        emp_pick = ttk.Combobox(bar, values=[f"{e[0]} | {e[1]}" for e in emps], width=30, state="readonly")
        emp_pick.pack(side="left", padx=5)
        m_var = tk.StringVar(value=str(datetime.date.today().month))
        y_var = tk.StringVar(value=str(datetime.date.today().year))
        tk.Label(bar, text=self.t("month"), bg="white").pack(side="left")
        ttk.Entry(bar, textvariable=m_var, width=5).pack(side="left", padx=5)
        tk.Label(bar, text=self.t("year"), bg="white").pack(side="left")
        ttk.Entry(bar, textvariable=y_var, width=7).pack(side="left", padx=5)
        return emp_pick, m_var, y_var

    def build_attendance(self):
        tk.Label(self.att_tab, text=self.t("attendance_help"), bg="white", fg="#EF4444").pack(anchor="e", pady=5, padx=10)
        self.att_emp, self.att_m, self.att_y = self.selectors(self.att_tab)
        self.att_emp.bind("<<ComboboxSelected>>", lambda e: self.refresh_attendance())
        
        bar = tk.Frame(self.att_tab, bg="white")
        bar.pack(fill="x", padx=10)
        tk.Label(bar, text=self.t("day"), bg="white").pack(side="left")
        self.att_day = tk.StringVar(value="1")
        ttk.Entry(bar, textvariable=self.att_day, width=6).pack(side="left", padx=5)
        tk.Label(bar, text=self.t("status"), bg="white").pack(side="left")
        self.att_value = tk.StringVar(value="1")
        ttk.Combobox(bar, textvariable=self.att_value, values=["1", "0", "0.5", "0.25"], width=8, state="readonly").pack(side="left", padx=5)
        ttk.Button(bar, text=self.t("record"), command=self.save_attendance, style="Accent.TButton").pack(side="left", padx=10)
        
        self.att_tree = self.tree(self.att_tab, ("day", "value"), [self.t("day"), self.t("status")], [150, 150])

    def selected_id(self, combo):
        val = combo.get()
        return val.split(" | ")[0] if " | " in val else ""

    def save_attendance(self):
        try:
            eid = self.selected_id(self.att_emp)
            m, y = int(self.att_m.get()), int(self.att_y.get())
            d, v = int(self.att_day.get()), float(self.att_value.get())
            if not eid: raise ValueError
            
            with self.store.con:
                self.store.con.execute("""INSERT INTO attendance(employee_id,year,month,day,value) VALUES(?,?,?,?,?)
                    ON CONFLICT(employee_id,year,month,day) DO UPDATE SET value=excluded.value""", (eid, y, m, d, v))
            self.refresh_attendance()
            self.refresh_dashboard() # تحديث لوحة التحكم بعد تسجيل الحضور
        except Exception as e:
            messagebox.showerror("Error", self.t("required"))

    def refresh_attendance(self):
        if not hasattr(self, "att_tree"): return
        self.att_tree.delete(*self.att_tree.get_children())
        eid = self.selected_id(self.att_emp)
        if not eid: return
        try:
            rows = self.store.con.execute("SELECT day,value FROM attendance WHERE employee_id=? AND year=? AND month=? ORDER BY day", (eid, int(self.att_y.get()), int(self.att_m.get()))).fetchall()
            for d, v in rows: self.att_tree.insert("", "end", values=(d, v))
        except: pass

    def build_entries(self):
        self.entry_emp, self.entry_m, self.entry_y = self.selectors(self.entry_tab)
        form = tk.Frame(self.entry_tab, bg="white")
        form.pack(fill="x", pady=10, padx=10)
        
        self.entry_kind = tk.StringVar(value="bonus")
        self.entry_label = tk.StringVar()
        self.entry_amount = tk.StringVar()
        self.entry_cnas = tk.IntVar(value=1)
        self.entry_irg = tk.IntVar(value=1)
        
        tk.Label(form, text=self.t("type"), bg="white").grid(row=0, column=0, padx=5, pady=5)
        ttk.Combobox(form, textvariable=self.entry_kind, values=["bonus", "advance", "deduction"], state="readonly", width=15).grid(row=0, column=1, padx=5)
        tk.Label(form, text=self.t("name"), bg="white").grid(row=0, column=2, padx=5)
        ttk.Entry(form, textvariable=self.entry_label, width=20).grid(row=0, column=3, padx=5)
        
        tk.Label(form, text=self.t("amount"), bg="white").grid(row=1, column=0, padx=5, pady=5)
        ttk.Entry(form, textvariable=self.entry_amount, width=15).grid(row=1, column=1, padx=5)
        ttk.Checkbutton(form, text=self.t("cnas"), variable=self.entry_cnas).grid(row=1, column=2)
        ttk.Checkbutton(form, text=self.t("irg"), variable=self.entry_irg).grid(row=1, column=3)
        
        ttk.Button(form, text=self.t("record"), command=self.save_entry, style="Accent.TButton").grid(row=2, column=3, pady=10, sticky="e")
        self.entries_tree = self.tree(self.entry_tab, ("kind", "label", "amount"), [self.t("type"), self.t("name"), self.t("amount")], [150, 250, 150])

    def save_entry(self):
        try:
            eid = self.selected_id(self.entry_emp)
            m, y = int(self.entry_m.get()), int(self.entry_y.get())
            amount = float(self.entry_amount.get())
            if not eid or amount <= 0: raise ValueError
            
            with self.store.con:
                self.store.con.execute("""INSERT INTO entries(employee_id,year,month,kind,label,amount,subject_cnas,subject_irg)
                    VALUES(?,?,?,?,?,?,?,?)""", (eid, y, m, self.entry_kind.get(), self.entry_label.get(), amount, self.entry_cnas.get(), self.entry_irg.get()))
            self.entry_amount.set("")
            messagebox.showinfo("", self.t("saved"))
            self.refresh_dashboard()
        except:
            messagebox.showerror("Error", self.t("required"))

    def build_payroll(self):
        bar = tk.Frame(self.pay_tab, bg="white")
        bar.pack(fill="x", pady=10, padx=10)
        self.pay_m = tk.StringVar(value=str(datetime.date.today().month))
        self.pay_y = tk.StringVar(value=str(datetime.date.today().year))
        
        tk.Label(bar, text=self.t("month"), bg="white").pack(side="left")
        ttk.Entry(bar, textvariable=self.pay_m, width=5).pack(side="left", padx=5)
        tk.Label(bar, text=self.t("year"), bg="white").pack(side="left")
        ttk.Entry(bar, textvariable=self.pay_y, width=7).pack(side="left", padx=5)
        
        ttk.Button(bar, text=self.t("calculate"), command=self.calculate_payroll, style="Accent.TButton").pack(side="left", padx=15)
        ttk.Button(bar, text=self.t("print_pdf"), command=self.generate_payslip_pdf).pack(side="left", padx=5)
        ttk.Button(bar, text=self.t("export"), command=self.export_payroll).pack(side="left", padx=5)
        
        cols = ("id", "name", "worked", "absent", "gross", "cnas", "irg", "advances", "deductions", "net")
        heads = [self.t("id"), self.t("name"), self.t("worked_days"), self.t("absence_days"), self.t("gross"), self.t("cnas_emp"), self.t("irg_amount"), self.t("advances"), self.t("deductions"), self.t("net")]
        self.pay_tree = self.tree(self.pay_tab, cols, heads, [75, 145, 75, 75, 105, 95, 85, 95, 100, 105])
        self.pay_results = []

    def monthly_attendance_totals(self, employee_id, year, month):
        """Days without a saved attendance row are treated as present by default."""
        days_in_month = calendar.monthrange(year, month)[1]
        row = self.store.con.execute(
            "SELECT COUNT(*), COALESCE(SUM(value), 0) FROM attendance "
            "WHERE employee_id=? AND year=? AND month=?",
            (employee_id, year, month)
        ).fetchone()
        recorded_days, recorded_value = row or (0, 0)
        worked = (days_in_month - recorded_days) + float(recorded_value or 0)
        worked = min(float(days_in_month), max(0.0, worked))
        return worked, max(0.0, days_in_month - worked), days_in_month

    def calculate_payroll(self):
        try:
            m, y = int(self.pay_m.get()), int(self.pay_y.get())
            if not 1 <= m <= 12 or y < 1900 or y > 9999:
                raise ValueError
        except (TypeError, ValueError):
            return messagebox.showerror("Error", "Invalid month/year")

        self.pay_tree.delete(*self.pay_tree.get_children())
        self.pay_results = []
        days_in_month = calendar.monthrange(y, m)[1]
        w_rate = float(self.store.setting("cnas_worker")) / 100

        for emp in self.store.employees():
            eid, name, _job, _hire, salary = emp[:5]
            salary = float(salary or 0)
            daily_rate = float(emp[14]) if len(emp) > 14 and emp[14] not in (None, "") else salary / days_in_month
            worked, absent, _ = self.monthly_attendance_totals(eid, y, m)
            absence_deduction = absent * daily_rate
            base = max(0.0, salary - absence_deduction)

            entries = self.store.con.execute(
                "SELECT kind, amount, COALESCE(subject_cnas,0), COALESCE(subject_irg,0) "
                "FROM entries WHERE employee_id=? AND year=? AND month=?", (eid, y, m)
            ).fetchall()
            bonus = sum(float(a) for k, a, _sc, _si in entries if k == "bonus")
            bonus_cnas = sum(float(a) for k, a, sc, _si in entries if k == "bonus" and sc)
            bonus_irg = sum(float(a) for k, a, _sc, si in entries if k == "bonus" and si)
            advances = sum(float(a) for k, a, _sc, _si in entries if k == "advance")
            deductions = sum(float(a) for k, a, _sc, _si in entries if k in ("deduction", "purchase", "lost", "hourly_ded"))

            gross = round(base + bonus, 2)
            cnas = round((base + bonus_cnas) * w_rate, 2)
            irg = progressive_irg(max(0.0, base + bonus_irg - cnas))
            net = round(gross - cnas - irg - advances - deductions, 2)

            self.pay_results.append((eid, name, worked, absent, gross, cnas, irg, advances, deductions, net))
            self.pay_tree.insert("", "end", values=(
                eid, name, f"{worked:g}", f"{absent:g}", f"{gross:,.2f}",
                f"{cnas:,.2f}", f"{irg:,.2f}", f"{advances:,.2f}",
                f"{deductions:,.2f}", f"{net:,.2f}"
            ))

    def generate_payslip_pdf(self):
        if not self.pay_results: return messagebox.showinfo("", self.t("no_data"))
        
        path = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF", "*.pdf")], initialfile=f"Payslips_{self.pay_y.get()}_{self.pay_m.get()}.pdf")
        if not path: return

        try:
            pdf = FPDF()
            font_path = resource_path("Amiri-Regular.ttf")
            if not os.path.exists(font_path):
                return messagebox.showerror("Error", "ملف الخط Amiri-Regular.ttf غير موجود.")
            pdf.add_font("Amiri", "", font_path)
            
            m, y = int(self.pay_m.get()), int(self.pay_y.get())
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
                emp_data = self.store.con.execute("SELECT * FROM employees WHERE id=?", (eid,)).fetchone()
                
                pdf.add_page()
                pdf.set_font("Amiri", size=10)
                
                pdf.set_fill_color(240, 248, 255) 
                pdf.rect(10, 10, 190, 30, 'F')
                pdf.set_xy(10, 12)
                pdf.set_font("Amiri", size=16)
                pdf.cell(0, 8, txt=pdf_text(comp_name, self.lang), align="C", ln=True)
                pdf.set_font("Amiri", size=10)
                pdf.cell(0, 5, txt=pdf_text(f"{comp_addr} | {comp_phone} | {comp_act}", self.lang), align="C", ln=True)
                
                pdf.ln(10)
                pdf.set_font("Amiri", size=18)
                pdf.cell(0, 10, txt=pdf_text(f"{self.t('payslip')} - {m_name} {y}", self.lang), align="C", ln=True)
                pdf.ln(5)

                pdf.set_font("Amiri", size=11)
                col_w = 95
                pdf.cell(col_w, 8, txt=pdf_text(f"{self.t('id')}: {eid}", self.lang), align=align)
                pdf.cell(col_w, 8, txt=pdf_text(f"{self.t('name')}: {name}", self.lang), align=align, ln=True)
                pdf.cell(col_w, 8, txt=pdf_text(f"{self.t('job')}: {emp_data[2] or ''}", self.lang), align=align)
                pdf.cell(col_w, 8, txt=pdf_text(f"{self.t('ss_number')}: {emp_data[12] or ''}", self.lang), align=align, ln=True)
                pdf.cell(col_w, 8, txt=pdf_text(f"{self.t('hire')}: {emp_data[3] or ''}", self.lang), align=align)
                pdf.cell(col_w, 8, txt=pdf_text(f"{self.t('marital')}: {emp_data[8] or ''}", self.lang), align=align, ln=True)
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

                add_row(self.t("salary"), "", emp_data[4])
                daily_rate = float(emp_data[14]) if emp_data[14] not in (None, "") else float(emp_data[4]) / calendar.monthrange(y, m)[1]
                absence_amount = absent * daily_rate
                add_row(self.t("absence_deduction"), f"{absent:g} {self.t('days')}", -absence_amount)
                add_row(self.t("bonus"), "", gross - max(0.0, float(emp_data[4]) - absence_amount))
                add_row(self.t("cnas_emp"), "", -cnas)
                add_row(self.t("irg_amount"), "", -irg)
                add_row(self.t("advances"), "", -advances)
                add_row(self.t("deductions"), "", -deductions)
                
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
            messagebox.showerror("Error", f"Failed: {str(e)}")

    def export_payroll(self):
        if not self.pay_results: return messagebox.showinfo("", self.t("no_data"))
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV", "*.csv")])
        if not path: return
        with open(path, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow(["ID", "Name", "Worked", "Absent", "Gross", "CNAS", "IRG", "Advances", "Deductions", "Net"])
            writer.writerows(self.pay_results)
        messagebox.showinfo("", self.t("saved"))

    def build_settings(self):
        sub_nb = ttk.Notebook(self.settings_tab)
        sub_nb.pack(fill="both", expand=True, padx=10, pady=10)
        
        comp_frame = tk.Frame(sub_nb, bg="white")
        sub_nb.add(comp_frame, text=self.t("company_info"))
        self.comp_vars = {}
        c_fields = [("comp_name", "comp_name"), ("comp_address", "comp_address"), ("comp_phone", "comp_phone"), ("comp_activity", "comp_activity"), ("comp_social", "comp_social"), ("manager", "manager")]
        for i, (k, label) in enumerate(c_fields):
            tk.Label(comp_frame, text=self.t(label), bg="white").grid(row=i, column=0, padx=20, pady=10, sticky="e")
            var = tk.StringVar(value=self.store.setting(k))
            self.comp_vars[k] = var
            ttk.Entry(comp_frame, textvariable=var, width=40).grid(row=i, column=1, padx=20, pady=10)

        pay_frame = tk.Frame(sub_nb, bg="white")
        sub_nb.add(pay_frame, text=self.t("manager_info"))
        self.pay_vars = {}
        tk.Label(pay_frame, text=self.t("paymaster"), bg="white").grid(row=0, column=0, padx=20, pady=10, sticky="e")
        p_var = tk.StringVar(value=self.store.setting("paymaster"))
        self.pay_vars["paymaster"] = p_var
        ttk.Entry(pay_frame, textvariable=p_var, width=40).grid(row=0, column=1, padx=20, pady=10)

        rate_frame = tk.Frame(sub_nb, bg="white")
        sub_nb.add(rate_frame, text=self.t("rates"))
        self.rate_vars = {}
        r_fields = [("cnas_worker", "worker_rate"), ("cnas_company", "company_rate"), ("fnpos", "fnpos_rate")]
        for i, (k, label) in enumerate(r_fields):
            tk.Label(rate_frame, text=self.t(label), bg="white").grid(row=i, column=0, padx=20, pady=10, sticky="e")
            var = tk.StringVar(value=self.store.setting(k))
            self.rate_vars[k] = var
            ttk.Entry(rate_frame, textvariable=var, width=15).grid(row=i, column=1, padx=20, pady=10)

        ttk.Button(self.settings_tab, text=self.t("save"), command=self.save_settings, style="Accent.TButton").pack(pady=20)

    def save_settings(self):
        try:
            with self.store.con:
                for k, v in self.comp_vars.items(): self.store.set_setting(k, v.get())
                for k, v in self.pay_vars.items(): self.store.set_setting(k, v.get())
                for k, v in self.rate_vars.items(): self.store.set_setting(k, float(v.get()))
            messagebox.showinfo("", self.t("saved"))
            self.refresh_dashboard() # تحديث لوحة التحكم بعد تغيير الإعدادات
        except Exception as e:
            messagebox.showerror("Error", f"Invalid data: {e}")

    def change_lang(self, _event=None):
        lang = self.lang_var.get()
        if lang not in I18N: return
        curr_tab = self.nb.index(self.nb.select())
        self.lang = lang
        self.store.set_setting("lang", lang)
        self.build()
        self.nb.select(curr_tab)

    def backup(self):
        path = filedialog.asksaveasfilename(defaultextension=".db", initialfile=f"backup_{datetime.date.today().isoformat()}.db")
        if not path: return
        try:
            target = sqlite3.connect(path)
            try:
                self.store.con.backup(target)
            finally:
                target.close()
            messagebox.showinfo("", self.t("saved"))
        except Exception as e: messagebox.showerror("Error", str(e))

    def on_close(self):
        self.store.close()
        self.destroy()

if __name__ == "__main__":
    PayrollApp().mainloop()
