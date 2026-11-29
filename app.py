# -*- coding: utf-8 -*-
"""Algerian Payroll - Desktop MVP | Python 3.10+ | Tkinter | SQLite"""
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

APP_NAME = "تسيير الأجور الجزائر"
APP_VERSION = "1.0.1"


def data_dir():
    folder = Path(os.environ.get("APPDATA", Path.home())) / "AlgeriaPayroll"
    folder.mkdir(parents=True, exist_ok=True)
    return folder


DB_PATH = data_dir() / "payroll.db"


def resource_path(filename):
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    return base / filename


I18N = {
    "AR": {
        "title": "نظام تسيير الأجور - الجزائر", "employees": "العمال", "attendance": "الحضور والغياب",
        "entries": "المنح والتسبيقات والاقتطاعات", "payroll": "حساب الرواتب", "settings": "الإعدادات",
        "add": "إضافة عامل", "edit": "تعديل", "delete": "تعطيل", "refresh": "تحديث",
        "id": "رقم العامل", "name": "الاسم واللقب", "job": "المنصب", "hire": "تاريخ التوظيف",
        "salary": "الأجر الأساسي الشهري (دج)", "active": "نشط", "save": "حفظ", "cancel": "إلغاء",
        "month": "الشهر", "year": "السنة", "day": "اليوم", "status": "الحالة",
        "present": "حضور", "absent": "غياب", "half": "نصف يوم", "quarter": "ربع يوم",
        "bonus": "منحة", "advance": "تسبيق", "deduction": "اقتطاع", "type": "النوع",
        "amount": "المبلغ (دج)", "cnas": "خاضع لـ CNAS", "irg": "خاضع لـ IRG", "note": "ملاحظة",
        "record": "تسجيل", "calculate": "حساب الرواتب", "employee": "العامل", "gross": "الأجر الخام",
        "cnas_emp": "CNAS العامل", "irg_amount": "IRG", "advances": "التسبيقات",
        "deductions": "الاقتطاعات", "net": "الصافي للدفع", "cnas_company": "CNAS المؤسسة",
        "fnpos": "FNPOS", "cost": "التكلفة الإجمالية", "export": "تصدير كشف CSV",
        "language": "اللغة", "worker_rate": "CNAS العامل %", "company_rate": "CNAS المؤسسة %",
        "fnpos_rate": "FNPOS %", "saved": "تم الحفظ بنجاح", "required": "يرجى ملء الحقول المطلوبة",
        "confirm_delete": "هل تريد تعطيل العامل المحدد؟", "select_employee": "اختر عاملاً أولاً",
        "backup": "نسخ احتياطي", "attendance_help": "أدخل 1 للحضور، 0 للغياب، 0.5 لنصف يوم، 0.25 لربع يوم.",
        "tax_warning": "الحسابات الضريبية والاجتماعية تقديرية وقابلة للتهيئة. يجب مراجعتها مع مختص أجور جزائري قبل اعتماد الرواتب.",
        "home": "الرئيسية", "dashboard": "لوحة القيادة", "welcome": "مرحباً بك في برنامج تسيير الأجور",
        "total_employees": "إجمالي العمال", "active_employees": "العمال النشطون",
        "inactive_employees": "العمال غير النشطين", "attendance_days": "أيام الحضور هذا الشهر",
        "absence_days": "أيام الغياب هذا الشهر", "net_payroll": "إجمالي صافي الأجور",
        "no_data": "لا توجد بيانات", "close": "إغلاق"
    },
    "EN": {
        "title": "Algerian Payroll System", "employees": "Employees", "attendance": "Attendance",
        "entries": "Bonuses / Advances / Deductions", "payroll": "Payroll", "settings": "Settings",
        "add": "Add employee", "edit": "Edit", "delete": "Deactivate", "refresh": "Refresh",
        "id": "Employee ID", "name": "Full name", "job": "Position", "hire": "Hire date",
        "salary": "Monthly base salary (DZD)", "active": "Active", "save": "Save", "cancel": "Cancel",
        "month": "Month", "year": "Year", "day": "Day", "status": "Status",
        "present": "Present", "absent": "Absent", "half": "Half day", "quarter": "Quarter day",
        "bonus": "Bonus", "advance": "Advance", "deduction": "Deduction", "type": "Type",
        "amount": "Amount (DZD)", "cnas": "Subject to CNAS", "irg": "Subject to IRG", "note": "Note",
        "record": "Save entry", "calculate": "Calculate payroll", "employee": "Employee", "gross": "Gross pay",
        "cnas_emp": "Employee CNAS", "irg_amount": "IRG", "advances": "Advances", "deductions": "Deductions",
        "net": "Net pay", "cnas_company": "Employer CNAS", "fnpos": "FNPOS", "cost": "Total cost",
        "export": "Export CSV", "language": "Language", "worker_rate": "Employee CNAS %",
        "company_rate": "Employer CNAS %", "fnpos_rate": "FNPOS %", "saved": "Saved successfully",
        "required": "Please complete required fields", "confirm_delete": "Deactivate selected employee?",
        "select_employee": "Select an employee first", "backup": "Backup",
        "attendance_help": "Enter 1 present, 0 absent, 0.5 half day, 0.25 quarter day.",
        "tax_warning": "Tax and social calculations are estimates. Verify with an Algerian payroll specialist before payment.",
        "home": "Home", "dashboard": "Dashboard", "welcome": "Welcome to Algerian Payroll",
        "total_employees": "Total employees", "active_employees": "Active employees",
        "inactive_employees": "Inactive employees", "attendance_days": "Attendance days this month",
        "absence_days": "Absence days this month", "net_payroll": "Total net payroll", "no_data": "No data", "close": "Close"
    },
    "FR": {
        "title": "Gestion de paie - Algérie", "employees": "Employés", "attendance": "Présence",
        "entries": "Primes / Avances / Retenues", "payroll": "Paie", "settings": "Paramètres",
        "add": "Ajouter employé", "edit": "Modifier", "delete": "Désactiver", "refresh": "Actualiser",
        "id": "Matricule", "name": "Nom et prénom", "job": "Poste", "hire": "Date d'embauche",
        "salary": "Salaire mensuel de base (DZD)", "active": "Actif", "save": "Enregistrer", "cancel": "Annuler",
        "month": "Mois", "year": "Année", "day": "Jour", "status": "Statut",
        "present": "Présent", "absent": "Absent", "half": "Demi-journée", "quarter": "Quart de journée",
        "bonus": "Prime", "advance": "Avance", "deduction": "Retenue", "type": "Type",
        "amount": "Montant (DZD)", "cnas": "Soumis CNAS", "irg": "Soumis IRG", "note": "Note",
        "record": "Enregistrer", "calculate": "Calculer la paie", "employee": "Employé", "gross": "Brut",
        "cnas_emp": "CNAS salarié", "irg_amount": "IRG", "advances": "Avances", "deductions": "Retenues",
        "net": "Net à payer", "cnas_company": "CNAS employeur", "fnpos": "FNPOS", "cost": "Coût total",
        "export": "Exporter CSV", "language": "Langue", "worker_rate": "CNAS salarié %",
        "company_rate": "CNAS employeur %", "fnpos_rate": "FNPOS %", "saved": "Enregistré",
        "required": "Veuillez remplir les champs obligatoires", "confirm_delete": "Désactiver cet employé ?",
        "select_employee": "Sélectionnez un employé", "backup": "Sauvegarde",
        "attendance_help": "Saisir 1 présent, 0 absent, 0.5 demi-journée, 0.25 quart de journée.",
        "tax_warning": "Les calculs fiscaux et sociaux sont estimatifs. Vérifiez-les avec un spécialiste algérien avant paiement.",
        "home": "Accueil", "dashboard": "Tableau de bord", "welcome": "Bienvenue dans le système de gestion de paie",
        "total_employees": "Nombre total d'employés", "active_employees": "Employés actifs",
        "inactive_employees": "Employés inactifs", "attendance_days": "Jours de présence ce mois",
        "absence_days": "Jours d'absence ce mois", "net_payroll": "Total net des salaires", "no_data": "Aucune donnée", "close": "Fermer"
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
        defaults = {"lang": "AR", "cnas_worker": "9", "cnas_company": "25", "fnpos": "0.5", "snmg": "24000"}
        for key, value in defaults.items():
            c.execute("INSERT OR IGNORE INTO settings VALUES(?,?)", (key, value))
        self.con.commit()

    def setting(self, key):
        row = self.con.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
        return row[0] if row else "0"

    def set_setting(self, key, value):
        self.con.execute("INSERT OR REPLACE INTO settings VALUES(?,?)", (key, str(value)))
        self.con.commit()

    def employees(self, include_inactive=False):
        query = "SELECT id,name,job,hire_date,base_salary,active FROM employees"
        if not include_inactive:
            query += " WHERE active=1"
        return self.con.execute(query + " ORDER BY name").fetchall()

    def close(self):
        self.con.close()


def progressive_irg(taxable):
    """Approximate monthly IRG calculation; verify the scale before payroll use."""
    amount = max(0.0, float(taxable))
    if amount <= 30000:
        return 0.0
    tax = 0.0
    remaining = amount
    brackets = [(20000, 0.00), (20000, 0.23), (40000, 0.27), (80000, 0.30), (160000, 0.33)]
    for width, rate in brackets:
        part = min(remaining, width)
        tax += part * rate
        remaining -= part
        if remaining <= 0:
            break
    if remaining > 0:
        tax += remaining * 0.35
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
        if self.lang not in I18N:
            self.lang = "AR"
        self.title(I18N[self.lang]["title"])
        self.geometry("1120x720")
        self.minsize(940, 620)
        self.configure(bg="#f3f5f8")
        self.style = ttk.Style(self)
        try:
            self.style.theme_use("clam")
        except tk.TclError:
            pass
        self.style.configure("Treeview", rowheight=28, font=("Arial", 10))
        self.style.configure("Treeview.Heading", font=("Arial", 10, "bold"))
        self.style.configure("TButton", font=("Arial", 10))
        self.build()
        self.protocol("WM_DELETE_WINDOW", self.on_close)

    def t(self, key):
        return I18N[self.lang].get(key, key)

    def refresh_dashboard(self):
        self.build()

    def build(self):
        for widget in self.winfo_children():
            widget.destroy()

        top = ttk.Frame(self, padding=10)
        top.pack(fill="x")
        try:
            self.logo_image = tk.PhotoImage(file=str(resource_path("logo.png")))
            factor = max(1, (self.logo_image.width() + 259) // 260)
            if factor > 1:
                self.logo_image = self.logo_image.subsample(factor, factor)
            ttk.Label(top, image=self.logo_image).pack(side="right", padx=(12, 4))
        except Exception:
            self.logo_image = None
        ttk.Label(top, text=self.t("title"), font=("Arial", 18, "bold")).pack(side="right", padx=8)
        self.lang_var = tk.StringVar(value=self.lang)
        ttk.Label(top, text=self.t("language")).pack(side="left", padx=(18, 4))
        language_box = ttk.Combobox(top, textvariable=self.lang_var, values=["AR", "EN", "FR"], width=5, state="readonly")
        language_box.pack(side="left")
        language_box.bind("<<ComboboxSelected>>", self.change_lang)
        ttk.Button(top, text=self.t("backup"), command=self.backup).pack(side="left", padx=10)

        main = ttk.Frame(self)
        main.pack(fill="both", expand=True, padx=12, pady=8)
        sidebar = tk.Frame(main, bg="#176B3A", width=210)
        sidebar.pack(side="right", fill="y")
        sidebar.pack_propagate(False)
        content = ttk.Frame(main, padding=12)
        content.pack(side="right", fill="both", expand=True)
        tk.Label(sidebar, text="Algeria Payroll", bg="#176B3A", fg="white", font=("Arial", 15, "bold")).pack(pady=(25, 20))

        self.nb = ttk.Notebook(content)
        self.nb.pack(fill="both", expand=True)
        self.home_tab = ttk.Frame(self.nb, padding=10)
        self.emp_tab = ttk.Frame(self.nb, padding=10)
        self.att_tab = ttk.Frame(self.nb, padding=10)
        self.entry_tab = ttk.Frame(self.nb, padding=10)
        self.pay_tab = ttk.Frame(self.nb, padding=10)
        self.settings_tab = ttk.Frame(self.nb, padding=10)
        tabs = [
            (self.home_tab, "home"), (self.emp_tab, "employees"), (self.att_tab, "attendance"),
            (self.entry_tab, "entries"), (self.pay_tab, "payroll"), (self.settings_tab, "settings")
        ]
        for tab, key in tabs:
            self.nb.add(tab, text=self.t(key))

        for index, (tab, key) in enumerate(tabs):
            tk.Button(sidebar, text=self.t(key), command=lambda i=index: self.nb.select(i),
                      bg="#25834B", fg="white", activebackground="#F39A24", activeforeground="white",
                      relief="flat", font=("Arial", 11, "bold"), padx=8, pady=12, cursor="hand2").pack(fill="x", padx=12, pady=5)

        self.build_home()
        self.build_employees()
        self.build_attendance()
        self.build_entries()
        self.build_payroll()
        self.build_settings()

    def build_home(self):
        home = tk.Frame(self.home_tab, bg="#F4F7F4")
        home.pack(fill="both", expand=True)
        tk.Label(home, text=self.t("welcome"), font=("Arial", 22, "bold"), bg="#F4F7F4", fg="#176B3A").pack(pady=(35, 10))
        tk.Label(home, text=self.t("dashboard"), font=("Arial", 14), bg="#F4F7F4", fg="#777777").pack(pady=5)

        stats = tk.Frame(home, bg="#F4F7F4")
        stats.pack(fill="x", padx=20, pady=15)
        total_employees = len(self.store.employees(include_inactive=True))
        active_employees = len(self.store.employees())
        inactive_employees = total_employees - active_employees
        today = datetime.date.today()
        attendance_rows = self.store.con.execute(
            "SELECT value FROM attendance WHERE year=? AND month=?", (today.year, today.month)
        ).fetchall()
        attendance_days = sum(row[0] for row in attendance_rows)
        absence_days = sum(1 for row in attendance_rows if row[0] == 0)
        total_net_payroll = self.month_net_total(today.year, today.month)
        stats_items = [
            (self.t("total_employees"), total_employees),
            (self.t("active_employees"), active_employees),
            (self.t("inactive_employees"), inactive_employees),
            (self.t("attendance_days"), attendance_days),
            (self.t("absence_days"), absence_days),
            (self.t("net_payroll"), f"{total_net_payroll:,.2f} DA")
        ]
        for col in range(3):
            stats.grid_columnconfigure(col, weight=1)
        for index, (label, value) in enumerate(stats_items):
            if index == 4:
                card_bg, value_color = "#FBEDEC", "#B5473D"
            elif index == 5:
                card_bg, value_color = "#FFF5DF", "#986B18"
            else:
                card_bg, value_color = "white", "#176B3A"
            card = tk.Frame(stats, bg=card_bg, highlightbackground="#D9E5DC", highlightthickness=1)
            card.grid(row=index // 3, column=2 - (index % 3), sticky="nsew", padx=8, pady=8)
            tk.Label(card, text=str(value), font=("Arial", 18, "bold"), bg=card_bg, fg=value_color).pack(pady=(15, 5))
            tk.Label(card, text=label, font=("Arial", 11, "bold"), bg=card_bg, fg="#555555", wraplength=180).pack(pady=(0, 15))

        ttk.Button(home, text=self.t("refresh"), command=self.refresh_dashboard).pack(anchor="e", padx=20, pady=8)
        nav = tk.Frame(home, bg="#F4F7F4")
        nav.pack(fill="x", padx=20, pady=15)
        for title, index in [(self.t("employees"), 1), (self.t("attendance"), 2), (self.t("entries"), 3), (self.t("payroll"), 4)]:
            tk.Button(nav, text=title, command=lambda i=index: self.nb.select(i), bg="#176B3A", fg="white",
                      activebackground="#25834B", relief="flat", font=("Arial", 12, "bold"), padx=15, pady=12,
                      cursor="hand2").pack(fill="x", pady=5)

    def month_net_total(self, year, month):
        total = 0.0
        worker_rate = float(self.store.setting("cnas_worker")) / 100
        days = calendar.monthrange(year, month)[1]
        for emp in self.store.employees():
            eid, _name, _job, _hire, salary, _active = emp
            attendance = self.store.con.execute(
                "SELECT SUM(value) FROM attendance WHERE employee_id=? AND year=? AND month=?", (eid, year, month)
            ).fetchone()[0]
            worked = float(attendance) if attendance is not None else days
            base = salary * min(1, worked / days)
            entries = self.store.con.execute(
                "SELECT kind,amount,subject_cnas,subject_irg FROM entries WHERE employee_id=? AND year=? AND month=?",
                (eid, year, month)
            ).fetchall()
            bonus = sum(a for k, a, _c, _i in entries if k == "bonus")
            cnas_bonus = sum(a for k, a, c, _i in entries if k == "bonus" and c)
            irg_bonus = sum(a for k, a, _c, i in entries if k == "bonus" and i)
            advances = sum(a for k, a, _c, _i in entries if k == "advance")
            deductions = sum(a for k, a, _c, _i in entries if k == "deduction")
            cnas = round((base + cnas_bonus) * worker_rate, 2)
            irg = progressive_irg(max(0, base + irg_bonus - cnas))
            total += base + bonus - cnas - irg - advances - deductions
        return round(total, 2)

    def tree(self, parent, cols, headings, widths=None):
        wrap = ttk.Frame(parent)
        wrap.pack(fill="both", expand=True, pady=8)
        tv = ttk.Treeview(wrap, columns=cols, show="headings")
        for index, col in enumerate(cols):
            tv.heading(col, text=headings[index])
            tv.column(col, width=(widths[index] if widths else 130), anchor="center")
        scrollbar = ttk.Scrollbar(wrap, orient="vertical", command=tv.yview)
        tv.configure(yscrollcommand=scrollbar.set)
        tv.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        return tv

    def build_employees(self):
        bar = ttk.Frame(self.emp_tab)
        bar.pack(fill="x")
        ttk.Button(bar, text=self.t("add"), command=self.employee_dialog).pack(side="left", padx=3)
        ttk.Button(bar, text=self.t("edit"), command=self.edit_employee).pack(side="left", padx=3)
        ttk.Button(bar, text=self.t("delete"), command=self.deactivate_employee).pack(side="left", padx=3)
        ttk.Button(bar, text=self.t("refresh"), command=self.refresh_employees).pack(side="left", padx=3)
        self.emp_tree = self.tree(self.emp_tab, ("id", "name", "job", "hire", "salary", "active"),
                                  [self.t("id"), self.t("name"), self.t("job"), self.t("hire"), self.t("salary"), self.t("active")],
                                  [100, 230, 150, 120, 150, 80])
        self.refresh_employees()

    def refresh_employees(self):
        if not hasattr(self, "emp_tree"):
            return
        self.emp_tree.delete(*self.emp_tree.get_children())
        for row in self.store.employees(True):
            self.emp_tree.insert("", "end", values=(row[0], row[1], row[2] or "", row[3] or "", f"{row[4]:,.2f}", self.t("active") if row[5] else "—"))

    def employee_dialog(self, row=None):
        win = tk.Toplevel(self)
        win.title(self.t("add"))
        win.transient(self)
        win.grab_set()
        win.geometry("440x360")
        fields = [("id", row[0] if row else ""), ("name", row[1] if row else ""),
                  ("job", row[2] if row else ""), ("hire", row[3] if row else datetime.date.today().isoformat()),
                  ("salary", row[4] if row else "")]
        variables = {}
        for index, (key, value) in enumerate(fields):
            ttk.Label(win, text=self.t(key)).grid(row=index, column=0, padx=12, pady=9, sticky="e")
            variable = tk.StringVar(value=str(value))
            variables[key] = variable
            ttk.Entry(win, textvariable=variable, width=30).grid(row=index, column=1, padx=12, pady=9)

        def save():
            try:
                employee_id = variables["id"].get().strip()
                name = variables["name"].get().strip()
                salary = float(variables["salary"].get().replace(",", ""))
                if not employee_id or not name or salary < 0:
                    raise ValueError
                if row:
                    self.store.con.execute("UPDATE employees SET id=?,name=?,job=?,hire_date=?,base_salary=? WHERE id=?",
                                           (employee_id, name, variables["job"].get(), variables["hire"].get(), salary, row[0]))
                else:
                    self.store.con.execute("INSERT INTO employees(id,name,job,hire_date,base_salary) VALUES(?,?,?,?,?)",
                                           (employee_id, name, variables["job"].get(), variables["hire"].get(), salary))
                self.store.con.commit()
                win.destroy()
                self.refresh_employees()
            except sqlite3.IntegrityError:
                messagebox.showerror("Error", "Employee ID already exists.")
            except (ValueError, TypeError):
                messagebox.showerror("Error", self.t("required") + " / Invalid salary")

        ttk.Button(win, text=self.t("save"), command=save).grid(row=5, column=1, pady=15, sticky="e")

    def selected_employee(self):
        selection = self.emp_tree.selection()
        if not selection:
            return None
        values = self.emp_tree.item(selection[0], "values")
        return self.store.con.execute("SELECT id,name,job,hire_date,base_salary,active FROM employees WHERE id=?", (values[0],)).fetchone()

    def edit_employee(self):
        row = self.selected_employee()
        if not row:
            messagebox.showinfo("", self.t("select_employee"))
            return
        self.employee_dialog(row)

    def deactivate_employee(self):
        row = self.selected_employee()
        if not row:
            messagebox.showinfo("", self.t("select_employee"))
            return
        if messagebox.askyesno("", self.t("confirm_delete")):
            self.store.con.execute("UPDATE employees SET active=0 WHERE id=?", (row[0],))
            self.store.con.commit()
            self.refresh_employees()

    def selectors(self, parent):
        bar = ttk.Frame(parent)
        bar.pack(fill="x")
        employees = self.store.employees()
        employee_pick = ttk.Combobox(bar, values=[f"{e[0]} | {e[1]}" for e in employees], width=30, state="readonly")
        employee_pick.pack(side="left", padx=4)
        month_var = tk.StringVar(value=str(datetime.date.today().month))
        year_var = tk.StringVar(value=str(datetime.date.today().year))
        ttk.Label(bar, text=self.t("month")).pack(side="left")
        ttk.Entry(bar, textvariable=month_var, width=5).pack(side="left", padx=4)
        ttk.Label(bar, text=self.t("year")).pack(side="left")
        ttk.Entry(bar, textvariable=year_var, width=7).pack(side="left", padx=4)
        return employee_pick, month_var, year_var

    def build_attendance(self):
        ttk.Label(self.att_tab, text=self.t("attendance_help")).pack(anchor="e", pady=5)
        bar = ttk.Frame(self.att_tab)
        bar.pack(fill="x")
        self.att_emp, self.att_m, self.att_y = self.selectors(self.att_tab)
        ttk.Label(bar, text=self.t("day")).pack(side="left")
        self.att_day = tk.StringVar(value=str(datetime.date.today().day))
        ttk.Entry(bar, textvariable=self.att_day, width=6).pack(side="left", padx=5)
        ttk.Label(bar, text=self.t("status")).pack(side="left")
        self.att_value = tk.StringVar(value="1")
        ttk.Combobox(bar, textvariable=self.att_value, values=["1", "0", "0.5", "0.25"], width=8, state="readonly").pack(side="left", padx=5)
        ttk.Button(bar, text=self.t("record"), command=self.save_attendance).pack(side="left", padx=8)
        self.att_tree = self.tree(self.att_tab, ("day", "value"), [self.t("day"), self.t("status")], [140, 180])
        ttk.Button(self.att_tab, text=self.t("refresh"), command=self.refresh_attendance).pack(anchor="e")

    def selected_id(self, combo):
        value = combo.get()
        return value.split(" | ", 1)[0] if " | " in value else ""

    def save_attendance(self):
        try:
            employee_id = self.selected_id(self.att_emp)
            month, year = int(self.att_m.get()), int(self.att_y.get())
            day, value = int(self.att_day.get()), float(self.att_value.get())
            if not employee_id or not 1 <= month <= 12 or not 1 <= day <= calendar.monthrange(year, month)[1] or value not in (0, 0.25, 0.5, 1):
                raise ValueError
            self.store.con.execute("""INSERT INTO attendance(employee_id,year,month,day,value) VALUES(?,?,?,?,?)
                ON CONFLICT(employee_id,year,month,day) DO UPDATE SET value=excluded.value""",
                (employee_id, year, month, day, value))
            self.store.con.commit()
            self.refresh_attendance()
            messagebox.showinfo("", self.t("saved"))
        except (ValueError, sqlite3.Error):
            messagebox.showerror("Error", self.t("required"))

    def refresh_attendance(self):
        if not hasattr(self, "att_tree"):
            return
        self.att_tree.delete(*self.att_tree.get_children())
        employee_id = self.selected_id(self.att_emp)
        if not employee_id:
            return
        try:
            rows = self.store.con.execute("SELECT day,value FROM attendance WHERE employee_id=? AND year=? AND month=? ORDER BY day",
                                          (employee_id, int(self.att_y.get()), int(self.att_m.get()))).fetchall()
            for day, value in rows:
                self.att_tree.insert("", "end", values=(day, value))
        except (ValueError, sqlite3.Error):
            pass

    def build_entries(self):
        self.entry_emp, self.entry_m, self.entry_y = self.selectors(self.entry_tab)
        form = ttk.Frame(self.entry_tab)
        form.pack(fill="x", pady=12)
        self.entry_kind = tk.StringVar(value="bonus")
        self.entry_label = tk.StringVar()
        self.entry_amount = tk.StringVar()
        self.entry_cnas = tk.IntVar(value=1)
        self.entry_irg = tk.IntVar(value=1)
        self.entry_note = tk.StringVar()
        ttk.Label(form, text=self.t("type")).grid(row=0, column=0, padx=5, pady=6)
        ttk.Combobox(form, textvariable=self.entry_kind, values=["bonus", "advance", "deduction"], state="readonly", width=15).grid(row=0, column=1, padx=5)
        ttk.Label(form, text=self.t("name")).grid(row=0, column=2, padx=5)
        ttk.Entry(form, textvariable=self.entry_label, width=22).grid(row=0, column=3, padx=5)
        ttk.Label(form, text=self.t("amount")).grid(row=1, column=0, padx=5, pady=6)
        ttk.Entry(form, textvariable=self.entry_amount, width=15).grid(row=1, column=1, padx=5)
        ttk.Checkbutton(form, text=self.t("cnas"), variable=self.entry_cnas).grid(row=1, column=2)
        ttk.Checkbutton(form, text=self.t("irg"), variable=self.entry_irg).grid(row=1, column=3)
        ttk.Label(form, text=self.t("note")).grid(row=2, column=0, padx=5)
        ttk.Entry(form, textvariable=self.entry_note, width=45).grid(row=2, column=1, columnspan=3, padx=5, sticky="w")
        ttk.Button(form, text=self.t("record"), command=self.save_entry).grid(row=3, column=3, pady=10, sticky="e")
        self.entries_tree = self.tree(self.entry_tab, ("kind", "label", "amount", "month", "year"),
                                      [self.t("type"), self.t("name"), self.t("amount"), self.t("month"), self.t("year")],
                                      [130, 200, 150, 100, 100])

    def save_entry(self):
        try:
            employee_id = self.selected_id(self.entry_emp)
            month, year = int(self.entry_m.get()), int(self.entry_y.get())
            amount = float(self.entry_amount.get())
            kind = self.entry_kind.get()
            if not employee_id or not 1 <= month <= 12 or amount <= 0:
                raise ValueError
            self.store.con.execute("""INSERT INTO entries(employee_id,year,month,kind,label,amount,subject_cnas,subject_irg,note)
                VALUES(?,?,?,?,?,?,?,?,?)""", (employee_id, year, month, kind, self.entry_label.get(), amount,
                                                   self.entry_cnas.get(), self.entry_irg.get(), self.entry_note.get()))
            self.store.con.commit()
            self.entry_amount.set("")
            self.entry_label.set("")
            self.entry_note.set("")
            messagebox.showinfo("", self.t("saved"))
        except (ValueError, sqlite3.Error):
            messagebox.showerror("Error", self.t("required"))

    def build_payroll(self):
        bar = ttk.Frame(self.pay_tab)
        bar.pack(fill="x")
        self.pay_m = tk.StringVar(value=str(datetime.date.today().month))
        self.pay_y = tk.StringVar(value=str(datetime.date.today().year))
        ttk.Label(bar, text=self.t("month")).pack(side="left")
        ttk.Entry(bar, textvariable=self.pay_m, width=5).pack(side="left", padx=5)
        ttk.Label(bar, text=self.t("year")).pack(side="left")
        ttk.Entry(bar, textvariable=self.pay_y, width=7).pack(side="left", padx=5)
        ttk.Button(bar, text=self.t("calculate"), command=self.calculate_payroll).pack(side="left", padx=12)
        ttk.Button(bar, text=self.t("export"), command=self.export_payroll).pack(side="left")
        columns = ("id", "name", "gross", "cnas", "irg", "advance", "deductions", "net", "employer", "fnpos", "cost")
        headings = [self.t("id"), self.t("name"), self.t("gross"), self.t("cnas_emp"), self.t("irg_amount"),
                    self.t("advances"), self.t("deductions"), self.t("net"), self.t("cnas_company"), self.t("fnpos"), self.t("cost")]
        self.pay_tree = self.tree(self.pay_tab, columns, headings, [80, 160, 100, 95, 90, 95, 95, 105, 110, 80, 110])
        self.pay_note = ttk.Label(self.pay_tab, text=self.t("tax_warning"), wraplength=1000, foreground="#9b5b00")
        self.pay_note.pack(anchor="e", pady=6)
        self.pay_results = []

    def calculate_payroll(self):
        try:
            month, year = int(self.pay_m.get()), int(self.pay_y.get())
            if not 1 <= month <= 12:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Invalid month/year")
            return
        self.pay_tree.delete(*self.pay_tree.get_children())
        self.pay_results = []
        days = calendar.monthrange(year, month)[1]
        worker_rate = float(self.store.setting("cnas_worker")) / 100
        company_rate = float(self.store.setting("cnas_company")) / 100
        fnpos_rate = float(self.store.setting("fnpos")) / 100
        for employee in self.store.employees():
            employee_id, name, _job, _hire, salary, _active = employee
            attendance = self.store.con.execute("SELECT SUM(value) FROM attendance WHERE employee_id=? AND year=? AND month=?",
                                                (employee_id, year, month)).fetchone()[0]
            worked = float(attendance) if attendance is not None else days
            base = salary * min(1, worked / days)
            entries = self.store.con.execute("SELECT kind,amount,subject_cnas,subject_irg FROM entries WHERE employee_id=? AND year=? AND month=?",
                                             (employee_id, year, month)).fetchall()
            bonus = sum(amount for kind, amount, _cnas, _irg in entries if kind == "bonus")
            cnas_bonus = sum(amount for kind, amount, cnas, _irg in entries if kind == "bonus" and cnas)
            irg_bonus = sum(amount for kind, amount, _cnas, irg in entries if kind == "bonus" and irg)
            advances = sum(amount for kind, amount, _cnas, _irg in entries if kind == "advance")
            deductions = sum(amount for kind, amount, _cnas, _irg in entries if kind == "deduction")
            gross = base + bonus
            cnas_base = base + cnas_bonus
            employee_cnas = round(cnas_base * worker_rate, 2)
            irg = progressive_irg(max(0, base + irg_bonus - employee_cnas))
            employer_cnas = round(cnas_base * company_rate, 2)
            fnpos = round(cnas_base * fnpos_rate, 2)
            net = round(gross - employee_cnas - irg - advances - deductions, 2)
            cost = round(gross + employer_cnas + fnpos, 2)
            values = (employee_id, name, gross, employee_cnas, irg, advances, deductions, net, employer_cnas, fnpos, cost)
            self.pay_results.append(values)
            self.pay_tree.insert("", "end", values=(employee_id, name, *[f"{value:,.2f}" for value in values[2:]]))
        self.pay_note.configure(text=self.t("tax_warning") + f"  |  {month_name(month, self.lang)} {year}")

    def export_payroll(self):
        if not self.pay_results:
            messagebox.showinfo("", self.t("no_data"))
            return
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV", "*.csv")],
                                            initialfile=f"Payroll_{self.pay_y.get()}_{self.pay_m.get()}.csv")
        if not path:
            return
        with open(path, "w", newline="", encoding="utf-8-sig") as file:
            writer = csv.writer(file)
            writer.writerow(["Employee ID", "Name", "Gross", "Employee CNAS", "IRG", "Advances", "Deductions", "Net", "Employer CNAS", "FNPOS", "Total cost"])
            writer.writerows(self.pay_results)
        messagebox.showinfo("", self.t("saved"))

    def build_settings(self):
        form = ttk.Frame(self.settings_tab)
        form.pack(anchor="ne", pady=12)
        self.rate_vars = {}
        for index, (key, label) in enumerate([("cnas_worker", "worker_rate"), ("cnas_company", "company_rate"), ("fnpos", "fnpos_rate")]):
            ttk.Label(form, text=self.t(label)).grid(row=index, column=0, padx=8, pady=8, sticky="e")
            variable = tk.StringVar(value=self.store.setting(key))
            self.rate_vars[key] = variable
            ttk.Entry(form, textvariable=variable, width=14).grid(row=index, column=1, padx=8, pady=8)
        ttk.Button(form, text=self.t("save"), command=self.save_settings).grid(row=4, column=1, pady=12, sticky="e")
        ttk.Label(self.settings_tab, text=self.t("tax_warning"), wraplength=900, foreground="#9b5b00").pack(anchor="e", pady=20)
        ttk.Label(self.settings_tab, text=f"{APP_NAME} v{APP_VERSION} | SQLite local database").pack(anchor="w", side="bottom")

    def save_settings(self):
        try:
            for key, variable in self.rate_vars.items():
                value = float(variable.get())
                if not 0 <= value <= 100:
                    raise ValueError
                self.store.set_setting(key, value)
            messagebox.showinfo("", self.t("saved"))
        except ValueError:
            messagebox.showerror("Error", "Invalid rate")

    def change_lang(self, _event=None):
        language = self.lang_var.get()
        if language not in I18N:
            return
        self.lang = language
        self.store.set_setting("lang", language)
        self.build()

    def backup(self):
        path = filedialog.asksaveasfilename(defaultextension=".db", filetypes=[("SQLite database", "*.db")],
                                            initialfile=f"payroll_backup_{datetime.date.today().isoformat()}.db")
        if not path:
            return
        try:
            shutil.copy2(DB_PATH, path)
            messagebox.showinfo("", self.t("saved"))
        except OSError as error:
            messagebox.showerror("Backup error", str(error))

    def on_close(self):
        self.store.close()
        self.destroy()


if __name__ == "__main__":
    PayrollApp().mainloop()
