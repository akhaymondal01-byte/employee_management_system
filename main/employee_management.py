"""Employee Management System (EMS)

A Python-based application designed to manage employee records,
departments, designations, attendance, leave applications,
salary information and report generation.

The system provides separate access for Admin, HR and Employees
using Tkinter for the GUI and JSON for data storage."""

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
import json
import os
import csv
from datetime import date

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "Data")

if not os.path.exists(DATA):
    os.mkdir(DATA)

FILE = os.path.join(DATA, "employee_management.json")
FIELDS = ['id', 'name', 'birth', 'gender', 'phone', 'email', 'address', 'department', 'designation', 'joined', 'employment', 'manager', 'status', 'salary', 'payment', 'emergency', 'balance']
LABELS = ['ID', 'Name', 'Birth date', 'Gender', 'Phone', 'Email', 'Address', 'Department', 'Designation', 'Joining date', 'Employment type', 'Manager', 'Status', 'Salary', 'Payment details', 'Emergency contact', 'Leave balance']

class EmployeeSystem:
    def __init__(self, root):
        self.root = root
        self.data = {'staff': {}, 'accounts': {}, 'roles': [], 'attendance': [], 'leave_requests': []}
        if os.path.exists(FILE):
            with open(FILE, encoding='utf-8') as f:
                self.data = json.load(f)
        else:
            self.save()
        root.title('PeopleDesk - Employee Management')
        root.geometry('1050x650')
        root.configure(bg='#f7f3e8')
        self.login()

    def save(self):
        with open(FILE, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, indent=4)

    def clear(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def ask(self, label, initial=''):
        value = simpledialog.askstring('PeopleDesk', label, initialvalue=initial, parent=self.root)
        if value is None:
            raise ValueError('Cancelled')
        return value.strip()

    def button(self, parent, name, action):
        def run():
            try:
                action()
            except (ValueError, KeyError, OSError) as e:
                if str(e) != 'Cancelled':
                    messagebox.showerror('Error', str(e))
        tk.Button(parent, text=name, command=run, bg='#285943', fg='white', padx=10).pack(side='left', padx=4, pady=5)

    def login(self):
        self.clear()
        first = not self.data['accounts']
        tk.Label(self.root, text='Create administrator' if first else 'PeopleDesk Login', font=('Arial', 24), bg='#f7f3e8').pack(pady=35)
        tk.Label(self.root, text='Username').pack()
        user = tk.Entry(self.root)
        user.pack(pady=8)
        tk.Label(self.root, text='Password').pack()
        password = tk.Entry(self.root, show='*')
        password.pack(pady=8)
        def enter():
            u, p = user.get().strip(), password.get()
            if not u or not p:
                raise ValueError('Enter username and password')
            if first:
                self.data['accounts'][u] = {'password': p, 'role': 'Admin', 'staff_id': None}
                self.save()
            account = self.data['accounts'].get(u, {})
            if account.get('password') != p:
                raise ValueError('Invalid login')
            self.role = account['role']
            self.ident = account['staff_id']
            if self.role == 'Employee' and self.data['staff'].get(self.ident, {}).get('status') != 'Active':
                raise ValueError('Inactive employee')
            self.menu()
        bar = tk.Frame(self.root)
        bar.pack(pady=15)
        self.button(bar, 'Create account' if first else 'Login', enter)

    def menu(self):
        self.clear()
        tk.Label(self.root, text='PeopleDesk | ' + self.role, bg='#285943', fg='white', font=('Arial', 22)).pack(fill='x', ipady=12)
        bar = tk.Frame(self.root)
        bar.pack(fill='x')
        if self.role != 'Employee':
            for name, action in [('Staff', self.staff), ('Departments', self.roles), ('Attendance', self.attendance), ('Leave', self.leave), ('Payroll', self.payroll), ('Reports', self.report)]:
                self.button(bar, name, action)
            if self.role == 'Admin':
                self.button(bar, 'Accounts', self.accounts)
        else:
            for name, action in [('Profile', self.profile), ('Attendance', self.attendance), ('Leave', self.leave), ('Payroll', self.payroll)]:
                self.button(bar, name, action)
        self.button(bar, 'Logout', self.login)
        self.page = tk.Frame(self.root, bg='#f7f3e8')
        self.page.pack(fill='both', expand=True, padx=12, pady=12)
        if self.role == 'Employee':
            self.profile()
        else:
            self.staff()

    def table(self, columns, rows):
        for widget in self.page.winfo_children():
            widget.destroy()
        self.tree = ttk.Treeview(self.page, columns=columns, show='headings')
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=120)
        for row in rows:
            self.tree.insert('', 'end', values=row)
        self.tree.pack(fill='both', expand=True)
        self.actions = tk.Frame(self.page)
        self.actions.pack()

    def selected(self):
        if not self.tree.selection():
            raise ValueError('Select a row first')
        return self.tree.item(self.tree.selection()[0], 'values')

    def staff(self, search=''):
        rows = []
        for r in self.data['staff'].values():
            if search.lower() in (r['id'] + ' ' + r['name'] + ' ' + r['department']).lower():
                rows.append([r['id'], r['name'], r['department'], r['designation'], r['status']])
        self.table(['ID', 'Name', 'Department', 'Designation', 'Status'], rows)
        self.button(self.actions, 'Add', self.edit_staff)
        self.button(self.actions, 'Edit / View', lambda: self.edit_staff(self.selected()[0]))
        self.button(self.actions, 'Search', lambda: self.staff(self.ask('ID, name or department')))
        self.button(self.actions, 'Show all', self.staff)
        self.button(self.actions, 'Deactivate', self.deactivate)

    def edit_staff(self, ident=None):
        old = self.data['staff'].get(ident, {'joined': str(date.today()), 'status': 'Active', 'balance': '12', 'salary': '0'})
        win = tk.Toplevel(self.root)
        win.title('Employee details')
        win.grab_set()
        entries = {}
        for i in range(len(FIELDS)):
            key = FIELDS[i]
            tk.Label(win, text=LABELS[i]).grid(row=i//2, column=(i%2)*2, padx=5, pady=6)
            entry = tk.Entry(win, width=23)
            entry.grid(row=i//2, column=(i%2)*2+1, padx=5)
            entry.insert(0, old.get(key, ''))
            if key == 'id' and ident:
                entry.configure(state='readonly')
            entries[key] = entry
        def save_record():
            r = {}
            for key in entries:
                r[key] = entries[key].get().strip()
            if not r['id'] or not r['name'] or (not ident and r['id'] in self.data['staff']):
                raise ValueError('Enter a unique ID and name')
            if [r['department'], r['designation']] not in self.data['roles']:
                raise ValueError('Add the department and designation first')
            if r['status'] not in ['Active', 'Inactive'] or float(r['salary']) < 0 or int(r['balance']) < 0:
                raise ValueError('Check status, salary and leave balance')
            if not date.fromisoformat(r['birth']) < date.fromisoformat(r['joined']) <= date.today():
                raise ValueError('Use valid dates in YYYY-MM-DD format')
            self.data['staff'][r['id']] = r
            self.save()
            win.destroy()
            self.staff()
        bar = tk.Frame(win)
        bar.grid(row=9, column=0, columnspan=4)
        self.button(bar, 'Save', save_record)

    def deactivate(self):
        self.data['staff'][self.selected()[0]]['status'] = 'Inactive'
        self.save()
        self.staff()

    def roles(self):
        self.table(['Department', 'Designation'], self.data['roles'])
        def add():
            role = [self.ask('Department'), self.ask('Designation')]
            if not all(role) or role in self.data['roles']:
                raise ValueError('Enter a new department and designation')
            self.data['roles'].append(role)
            self.save()
            self.roles()
        self.button(self.actions, 'Add role', add)

    def attendance(self):
        rows = []
        for r in self.data['attendance']:
            if self.role != 'Employee' or r[0] == self.ident:
                rows.append(r)
        self.table(['ID', 'Date', 'Status'], rows)
        def mark():
            ident = self.ask('Employee ID')
            day = self.ask('Date YYYY-MM-DD', str(date.today()))
            status = self.ask('Present / Absent / Half day')
            if ident not in self.data['staff'] or date.fromisoformat(day) > date.today() or status not in ['Present', 'Absent', 'Half day']:
                raise ValueError('Invalid attendance details')
            for r in self.data['attendance'][:]:
                if r[:2] == [ident, day]:
                    self.data['attendance'].remove(r)
            self.data['attendance'].append([ident, day, status])
            self.save()
            self.attendance()
        if self.role != 'Employee':
            self.button(self.actions, 'Mark attendance', mark)

    def leave(self):
        requests = self.data['leave_requests']
        rows = []
        for r in requests:
            if self.role != 'Employee' or r[1] == self.ident:
                rows.append(r)
        self.table(['No', 'ID', 'From', 'To', 'Days', 'Reason', 'Status'], rows)
        def apply():
            start = date.fromisoformat(self.ask('From YYYY-MM-DD'))
            end = date.fromisoformat(self.ask('To YYYY-MM-DD'))
            days = (end-start).days+1
            if days < 1:
                raise ValueError('Invalid dates')
            for r in requests:
                if r[1] == self.ident and r[6] != 'Rejected' and r[2] <= str(end) and r[3] >= str(start):
                    raise ValueError('Overlapping leave request')
            requests.append([len(requests)+1, self.ident, str(start), str(end), days, self.ask('Reason'), 'Pending'])
            self.save()
            self.leave()
        def review(status):
            for r in requests:
                if str(r[0]) == self.selected()[0] and r[6] == 'Pending':
                    employee = self.data['staff'][r[1]]
                    if status == 'Approved':
                        balance = int(employee['balance']) - int(r[4])
                        if balance < 0:
                            raise ValueError('Insufficient leave balance')
                        employee['balance'] = balance
                    r[6] = status
                    self.save()
                    self.leave()
                    return
            raise ValueError('Select pending request')
        if self.role == 'Employee':
            self.button(self.actions, 'Apply', apply)
        else:
            self.button(self.actions, 'Approve', lambda: review('Approved'))
            self.button(self.actions, 'Reject', lambda: review('Rejected'))

    def payroll(self):
        rows = []
        for r in self.data['staff'].values():
            if self.role != 'Employee' or r['id'] == self.ident:
                rows.append([r['id'], r['name'], r['salary'], r['payment']])
        self.table(['ID', 'Name', 'Salary', 'Payment'], rows)
        def update():
            r = self.data['staff'][self.selected()[0]]
            salary = float(self.ask('Salary', r['salary']))
            if not 0 <= salary < float('inf'):
                raise ValueError('Invalid salary')
            payment = self.ask('Payment details', r['payment'])
            r['salary'], r['payment'] = salary, payment
            self.save()
            self.payroll()
        if self.role != 'Employee':
            self.button(self.actions, 'Update salary', update)

    def accounts(self):
        rows = []
        for u, a in self.data['accounts'].items():
            rows.append([u, a['role'], a['staff_id'] or ''])
        self.table(['Username', 'Role', 'Employee ID'], rows)
        def add():
            u, p = self.ask('Username'), self.ask('Password')
            role = self.ask('Admin / HR / Employee')
            ident = None
            if role == 'Employee':
                ident = self.ask('Employee ID')
                if ident not in self.data['staff']:
                    raise ValueError('Unknown employee')
            if not u or not p or u in self.data['accounts'] or role not in ['Admin', 'HR', 'Employee']:
                raise ValueError('Invalid account details')
            self.data['accounts'][u] = {'password': p, 'role': role, 'staff_id': ident}
            self.save()
            self.accounts()
        def remove():
            u = self.selected()[0]
            if self.data['accounts'][u]['role'] == 'Admin':
                raise ValueError('Cannot remove administrator')
            del self.data['accounts'][u]
            self.save()
            self.accounts()
        self.button(self.actions, 'Add account', add)
        self.button(self.actions, 'Remove account', remove)

    def profile(self):
        r = self.data['staff'][self.ident]
        rows = []
        for i in range(len(FIELDS)):
            rows.append([LABELS[i], r[FIELDS[i]]])
        self.table(['Field', 'Value'], rows)
        def edit():
            label = self.selected()[0]
            key = FIELDS[LABELS.index(label)]
            if key not in ['phone', 'email', 'address', 'emergency']:
                raise ValueError('Select a contact field')
            r[key] = self.ask(label, r[key])
            self.save()
            self.profile()
        self.button(self.actions, 'Edit contact field', edit)

    def report(self):
        kind = self.ask('Report: staff / attendance / leave / salary')
        rows = []
        if kind == 'staff' or kind == 'salary':
            headers = ['ID', 'Name', 'Department', 'Designation', 'Status'] if kind == 'staff' else ['ID', 'Name', 'Salary']
            for r in self.data['staff'].values():
                if kind == 'staff':
                    rows.append([r['id'], r['name'], r['department'], r['designation'], r['status']])
                else:
                    rows.append([r['id'], r['name'], r['salary']])
        elif kind == 'attendance':
            headers, rows = ['ID', 'Date', 'Status'], self.data['attendance']
        elif kind == 'leave':
            headers, rows = ['No', 'ID', 'From', 'To', 'Days', 'Reason', 'Status'], self.data['leave_requests']
        else:
            raise ValueError('Unknown report')
        path = filedialog.asksaveasfilename(defaultextension='.csv', filetypes=[('CSV', '*.csv')])
        if path:
            with open(path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(headers)
                writer.writerows(rows)
            messagebox.showinfo('Report', 'Saved successfully')

if __name__ == '__main__':
    root = tk.Tk()
    EmployeeSystem(root)
    root.mainloop()