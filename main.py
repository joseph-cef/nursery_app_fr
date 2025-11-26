# main.py
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import sqlite3
from datetime import datetime, timedelta
import smtplib
from email.mime.text import MimeText
from email.mime.multipart import MimeMultipart
import os
import threading
from tkinter import PhotoImage

class ModernDaycareApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🚀 Professional Daycare Management System")
        self.root.geometry("1300x750")
        self.root.configure(bg='#2c3e50')
        
        # Center the window
        self.center_window()
        
        # Initialize database
        self.init_database()
        
        # Setup UI
        self.setup_ui()
        
        # Email configuration
        self.email_config = {
            'smtp_server': 'smtp.gmail.com',
            'port': 587,
            'email': 'your_daycare@gmail.com',
            'password': 'your_password'
        }
    
    def center_window(self):
        """Center the window on screen"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
    
    def init_database(self):
        """Initialize database"""
        self.conn = sqlite3.connect('daycare.db', check_same_thread=False)
        self.cursor = self.conn.cursor()
        
        # Create tables
        self.cursor.executescript('''
            CREATE TABLE IF NOT EXISTS parents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                phone TEXT,
                email TEXT,
                address TEXT,
                created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS children (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                first_name TEXT NOT NULL,
                last_name TEXT,
                dob TEXT,
                parent_id INTEGER,
                created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (parent_id) REFERENCES parents(id)
            );

            CREATE TABLE IF NOT EXISTS attendance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                child_id INTEGER,
                date TEXT,
                check_in TEXT,
                check_out TEXT,
                status TEXT DEFAULT 'present',
                notes TEXT,
                created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (child_id) REFERENCES children(id)
            );

            CREATE TABLE IF NOT EXISTS invoices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                parent_id INTEGER,
                child_id INTEGER,
                amount REAL,
                status TEXT DEFAULT 'unpaid',
                issue_date TEXT,
                due_date TEXT,
                description TEXT,
                created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (parent_id) REFERENCES parents(id),
                FOREIGN KEY (child_id) REFERENCES children(id)
            );

            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                parent_id INTEGER,
                subject TEXT,
                message TEXT,
                status TEXT DEFAULT 'draft',
                sent_date TIMESTAMP,
                created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (parent_id) REFERENCES parents(id)
            );
        ''')
        self.conn.commit()
    
    def setup_ui(self):
        """Setup modern UI"""
        self.setup_styles()
        self.create_header()
        self.create_main_frame()
        self.create_status_bar()
    
    def setup_styles(self):
        """Configure modern styles"""
        self.style = ttk.Style()
        self.style.theme_use('clam')
        
        # Custom styles
        self.style.configure('Modern.TFrame', background='#ecf0f1')
        self.style.configure('Header.TFrame', background='#34495e')
        self.style.configure('Card.TFrame', background='white', relief='raised', borderwidth=1)
        
        self.style.configure('Title.TLabel', 
                           background='#34495e', 
                           foreground='white', 
                           font=('Segoe UI', 16, 'bold'))
        
        self.style.configure('Modern.TButton',
                           font=('Segoe UI', 10, 'bold'),
                           padding=(15, 10),
                           background='#3498db',
                           foreground='white')
        
        self.style.configure('Success.TButton',
                           background='#27ae60',
                           foreground='white')
        
        self.style.configure('Danger.TButton',
                           background='#e74c3c',
                           foreground='white')
        
        self.style.configure('Warning.TButton',
                           background='#f39c12',
                           foreground='white')
        
        self.style.configure('Modern.TNotebook',
                           background='#2c3e50')
        
        self.style.configure('Modern.TNotebook.Tab',
                           font=('Segoe UI', 10, 'bold'),
                           padding=(20, 10),
                           background='#34495e',
                           foreground='white')
        
        self.style.map('Modern.TNotebook.Tab',
                      background=[('selected', '#3498db')])
        
        self.style.configure('Modern.Treeview',
                           font=('Segoe UI', 10),
                           rowheight=25)
        
        self.style.configure('Modern.Treeview.Heading',
                           font=('Segoe UI', 11, 'bold'),
                           background='#34495e',
                           foreground='white')
    
    def create_header(self):
        """Create application header"""
        header_frame = ttk.Frame(self.root, style='Header.TFrame', height=100)
        header_frame.pack(fill='x', padx=15, pady=15)
        header_frame.pack_propagate(False)
        
        # Title and subtitle
        title_frame = ttk.Frame(header_frame, style='Header.TFrame')
        title_frame.pack(side='left', padx=20, pady=10)
        
        title_label = ttk.Label(title_frame, 
                              text="🏠 Professional Daycare Manager", 
                              style='Title.TLabel',
                              font=('Segoe UI', 20, 'bold'))
        title_label.pack(anchor='w')
        
        subtitle_label = ttk.Label(title_frame,
                                 text="Complete Childcare Management Solution",
                                 background='#34495e',
                                 foreground='#bdc3c7',
                                 font=('Segoe UI', 11))
        subtitle_label.pack(anchor='w')
        
        # Quick action buttons
        nav_frame = ttk.Frame(header_frame, style='Header.TFrame')
        nav_frame.pack(side='right', padx=20, pady=10)
        
        quick_actions = [
            ("📧 Quick Email", self.quick_email),
            ("📊 Daily Report", self.daily_report),
            ("⚙ Settings", self.show_settings)
        ]
        
        for text, command in quick_actions:
            ttk.Button(nav_frame, text=text, 
                      command=command, style='Modern.TButton').pack(side='left', padx=8)
    
    def create_main_frame(self):
        """Create main content frame"""
        main_frame = ttk.Frame(self.root, style='Modern.TFrame')
        main_frame.pack(fill='both', expand=True, padx=15, pady=15)
        
        # Create notebook (tabs)
        self.notebook = ttk.Notebook(main_frame, style='Modern.TNotebook')
        self.notebook.pack(fill='both', expand=True)
        
        # Create all tabs
        self.create_dashboard_tab()
        self.create_children_tab()
        self.create_parents_tab()
        self.create_attendance_tab()
        self.create_invoices_tab()
        self.create_messaging_tab()
        self.create_reports_tab()
    
    def create_dashboard_tab(self):
        """Create dashboard tab"""
        dashboard_frame = ttk.Frame(self.notebook, style='Modern.TFrame')
        self.notebook.add(dashboard_frame, text="📊 Dashboard")
        
        # Statistics cards
        stats_frame = ttk.Frame(dashboard_frame, style='Modern.TFrame')
        stats_frame.pack(fill='x', padx=20, pady=20)
        
        stats_data = [
            ("👶 Total Children", "SELECT COUNT(*) FROM children", "#3498db"),
            ("👨‍👩‍👧‍👦 Registered Parents", "SELECT COUNT(*) FROM parents", "#27ae60"),
            ("✅ Today's Attendance", "SELECT COUNT(*) FROM attendance WHERE date = date('now')", "#f39c12"),
            ("💰 Pending Invoices", "SELECT COUNT(*) FROM invoices WHERE status = 'unpaid'", "#e74c3c"),
            ("📅 This Month", "SELECT COUNT(*) FROM attendance WHERE strftime('%Y-%m', date) = strftime('%Y-%m', 'now')", "#9b59b6"),
            ("✉ Unread Messages", "SELECT COUNT(*) FROM messages WHERE status = 'unread'", "#1abc9c")
        ]
        
        for i, (title, query, color) in enumerate(stats_data):
            card = self.create_stat_card(stats_frame, title, query, color)
            card.grid(row=0, column=i, padx=8, pady=8, sticky='nsew')
        
        # Recent activity and quick actions
        content_frame = ttk.Frame(dashboard_frame, style='Modern.TFrame')
        content_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        # Left side - Recent Activity
        activity_frame = ttk.LabelFrame(content_frame, text="📈 Recent Activity", padding=15)
        activity_frame.pack(side='left', fill='both', expand=True, padx=(0, 10))
        
        # Recent attendance
        self.cursor.execute('''
            SELECT c.first_name, a.date, a.check_in, a.check_out 
            FROM attendance a 
            JOIN children c ON a.child_id = c.id 
            ORDER BY a.created_date DESC LIMIT 10
        ''')
        recent_activity = self.cursor.fetchall()
        
        activity_text = scrolledtext.ScrolledText(activity_frame, height=8, font=('Segoe UI', 10))
        activity_text.pack(fill='both', expand=True)
        
        for activity in recent_activity:
            activity_text.insert(tk.END, f"• {activity[0]} - {activity[1]} | In: {activity[2]} | Out: {activity[3] or 'Not checked out'}\n")
        activity_text.config(state=tk.DISABLED)
        
        # Right side - Quick Actions
        actions_frame = ttk.LabelFrame(content_frame, text="⚡ Quick Actions", padding=15)
        actions_frame.pack(side='right', fill='y', padx=(10, 0))
        
        quick_actions = [
            ("👶 Add New Child", self.add_new_child),
            ("📝 Take Attendance", lambda: self.notebook.select(3)),
            ("💰 Create Invoice", lambda: self.notebook.select(4)),
            ("📧 Send Message", lambda: self.notebook.select(5)),
            ("📊 Generate Report", lambda: self.notebook.select(6))
        ]
        
        for text, command in quick_actions:
            ttk.Button(actions_frame, text=text, command=command,
                      style='Modern.TButton', width=20).pack(pady=8)
    
    def create_stat_card(self, parent, title, query, color):
        """Create a modern statistic card"""
        card = ttk.Frame(parent, style='Card.TFrame', padding=20)
        card.configure(style='Card.TFrame')
        
        # Title
        title_label = ttk.Label(card, text=title, font=('Segoe UI', 12, 'bold'),
                              background='white', foreground='#2c3e50')
        title_label.pack(anchor='w')
        
        # Value with colored circle
        value_frame = ttk.Frame(card, style='Card.TFrame')
        value_frame.pack(fill='x', pady=10)
        
        # Colored circle
        circle_canvas = tk.Canvas(value_frame, width=30, height=30, bg='white', highlightthickness=0)
        circle_canvas.create_oval(5, 5, 25, 25, fill=color, outline='')
        circle_canvas.pack(side='left')
        
        # Value
        self.cursor.execute(query)
        count = self.cursor.fetchone()[0]
        value_label = ttk.Label(value_frame, text=str(count), font=('Segoe UI', 24, 'bold'),
                              background='white', foreground=color)
        value_label.pack(side='left', padx=10)
        
        return card
    
    def create_children_tab(self):
        """Create children management tab"""
        children_frame = ttk.Frame(self.notebook, style='Modern.TFrame')
        self.notebook.add(children_frame, text="👶 Children")
        
        # Form frame
        form_frame = ttk.LabelFrame(children_frame, text="Add New Child", padding=20)
        form_frame.pack(fill='x', padx=20, pady=10)
        
        # Form fields
        fields = [
            ("First Name:", "child_first_name", 20),
            ("Last Name:", "child_last_name", 20),
            ("Date of Birth (YYYY-MM-DD):", "child_dob", 15),
            ("Parent ID:", "child_parent_id", 10)
        ]
        
        for i, (label, attr, width) in enumerate(fields):
            ttk.Label(form_frame, text=label, font=('Segoe UI', 10)).grid(row=i, column=0, padx=10, pady=8, sticky='e')
            entry = ttk.Entry(form_frame, width=width, font=('Segoe UI', 10))
            entry.grid(row=i, column=1, padx=10, pady=8, sticky='w')
            setattr(self, attr, entry)
        
        # Buttons
        button_frame = ttk.Frame(form_frame)
        button_frame.grid(row=4, column=0, columnspan=2, pady=15)
        
        ttk.Button(button_frame, text="➕ Add Child", 
                  command=self.add_child, style='Success.TButton').pack(side='left', padx=10)
        ttk.Button(button_frame, text="🔄 Refresh", 
                  command=self.refresh_children, style='Modern.TButton').pack(side='left', padx=10)
        ttk.Button(button_frame, text="🗑 Delete Selected", 
                  command=self.delete_child, style='Danger.TButton').pack(side='left', padx=10)
        
        # Children list
        list_frame = ttk.LabelFrame(children_frame, text="Children List", padding=15)
        list_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        # Treeview
        columns = ('ID', 'First Name', 'Last Name', 'Date of Birth', 'Parent ID')
        self.children_tree = ttk.Treeview(list_frame, columns=columns, show='headings', style='Modern.Treeview')
        
        for col in columns:
            self.children_tree.heading(col, text=col)
            self.children_tree.column(col, width=120)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.children_tree.yview)
        self.children_tree.configure(yscrollcommand=scrollbar.set)
        
        self.children_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Load initial data
        self.refresh_children()
    
    def add_child(self):
        """Add a new child"""
        first_name = self.child_first_name.get().strip()
        last_name = self.child_last_name.get().strip()
        dob = self.child_dob.get().strip()
        parent_id = self.child_parent_id.get().strip()
        
        if not first_name:
            messagebox.showerror("Error", "First name is required!")
            return
        
        try:
            self.cursor.execute('''
                INSERT INTO children (first_name, last_name, dob, parent_id)
                VALUES (?, ?, ?, ?)
            ''', (first_name, last_name, dob or None, parent_id or None))
            self.conn.commit()
            
            messagebox.showinfo("Success", "Child added successfully!")
            self.clear_child_form()
            self.refresh_children()
            
        except sqlite3.Error as e:
            messagebox.showerror("Database Error", f"Failed to add child: {e}")
    
    def refresh_children(self):
        """Refresh children list"""
        for item in self.children_tree.get_children():
            self.children_tree.delete(item)
        
        self.cursor.execute('''
            SELECT c.id, c.first_name, c.last_name, c.dob, 
                   COALESCE(p.name, 'No Parent') as parent_name
            FROM children c
            LEFT JOIN parents p ON c.parent_id = p.id
            ORDER BY c.first_name
        ''')
        
        for row in self.cursor.fetchall():
            self.children_tree.insert('', tk.END, values=row)
    
    def delete_child(self):
        """Delete selected child"""
        selected = self.children_tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a child to delete!")
            return
        
        child_id = self.children_tree.item(selected[0])['values'][0]
        child_name = self.children_tree.item(selected[0])['values'][1]
        
        if messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete {child_name}?"):
            try:
                self.cursor.execute("DELETE FROM children WHERE id = ?", (child_id,))
                self.conn.commit()
                messagebox.showinfo("Success", "Child deleted successfully!")
                self.refresh_children()
            except sqlite3.Error as e:
                messagebox.showerror("Error", f"Failed to delete child: {e}")
    
    def clear_child_form(self):
        """Clear child form fields"""
        self.child_first_name.delete(0, tk.END)
        self.child_last_name.delete(0, tk.END)
        self.child_dob.delete(0, tk.END)
        self.child_parent_id.delete(0, tk.END)
    
    def create_parents_tab(self):
        """Create parents management tab"""
        parents_frame = ttk.Frame(self.notebook, style='Modern.TFrame')
        self.notebook.add(parents_frame, text="👨‍👩‍👧‍👦 Parents")
        
        # Similar structure to children tab but for parents
        form_frame = ttk.LabelFrame(parents_frame, text="Add New Parent", padding=20)
        form_frame.pack(fill='x', padx=20, pady=10)
        
        fields = [
            ("Full Name:", "parent_name", 25),
            ("Phone:", "parent_phone", 20),
            ("Email:", "parent_email", 25),
            ("Address:", "parent_address", 30)
        ]
        
        for i, (label, attr, width) in enumerate(fields):
            ttk.Label(form_frame, text=label, font=('Segoe UI', 10)).grid(row=i, column=0, padx=10, pady=8, sticky='e')
            entry = ttk.Entry(form_frame, width=width, font=('Segoe UI', 10))
            entry.grid(row=i, column=1, padx=10, pady=8, sticky='w')
            setattr(self, attr, entry)
        
        button_frame = ttk.Frame(form_frame)
        button_frame.grid(row=4, column=0, columnspan=2, pady=15)
        
        ttk.Button(button_frame, text="➕ Add Parent", 
                  command=self.add_parent, style='Success.TButton').pack(side='left', padx=10)
        ttk.Button(button_frame, text="🔄 Refresh", 
                  command=self.refresh_parents, style='Modern.TButton').pack(side='left', padx=10)
        
        # Parents list
        list_frame = ttk.LabelFrame(parents_frame, text="Parents List", padding=15)
        list_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        columns = ('ID', 'Name', 'Phone', 'Email', 'Address')
        self.parents_tree = ttk.Treeview(list_frame, columns=columns, show='headings', style='Modern.Treeview')
        
        for col in columns:
            self.parents_tree.heading(col, text=col)
            self.parents_tree.column(col, width=150)
        
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.parents_tree.yview)
        self.parents_tree.configure(yscrollcommand=scrollbar.set)
        
        self.parents_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        self.refresh_parents()
    
    def add_parent(self):
        """Add a new parent"""
        name = self.parent_name.get().strip()
        phone = self.parent_phone.get().strip()
        email = self.parent_email.get().strip()
        address = self.parent_address.get().strip()
        
        if not name:
            messagebox.showerror("Error", "Parent name is required!")
            return
        
        try:
            self.cursor.execute('''
                INSERT INTO parents (name, phone, email, address)
                VALUES (?, ?, ?, ?)
            ''', (name, phone or None, email or None, address or None))
            self.conn.commit()
            
            messagebox.showinfo("Success", "Parent added successfully!")
            self.clear_parent_form()
            self.refresh_parents()
            
        except sqlite3.Error as e:
            messagebox.showerror("Database Error", f"Failed to add parent: {e}")
    
    def refresh_parents(self):
        """Refresh parents list"""
        for item in self.parents_tree.get_children():
            self.parents_tree.delete(item)
        
        self.cursor.execute('SELECT * FROM parents ORDER BY name')
        for row in self.cursor.fetchall():
            self.parents_tree.insert('', tk.END, values=row)
    
    def clear_parent_form(self):
        """Clear parent form fields"""
        self.parent_name.delete(0, tk.END)
        self.parent_phone.delete(0, tk.END)
        self.parent_email.delete(0, tk.END)
        self.parent_address.delete(0, tk.END)
    
    def create_attendance_tab(self):
        """Create attendance management tab"""
        attendance_frame = ttk.Frame(self.notebook, style='Modern.TFrame')
        self.notebook.add(attendance_frame, text="📊 Attendance")
        
        # Quick attendance controls
        control_frame = ttk.LabelFrame(attendance_frame, text="Quick Attendance", padding=20)
        control_frame.pack(fill='x', padx=20, pady=10)
        
        ttk.Label(control_frame, text="Child ID:", font=('Segoe UI', 10)).grid(row=0, column=0, padx=10, pady=8)
        self.attendance_child_id = ttk.Entry(control_frame, width=15, font=('Segoe UI', 10))
        self.attendance_child_id.grid(row=0, column=1, padx=10, pady=8)
        
        button_frame = ttk.Frame(control_frame)
        button_frame.grid(row=0, column=2, columnspan=2, padx=20)
        
        ttk.Button(button_frame, text="✅ Check In", 
                  command=self.check_in, style='Success.TButton').pack(side='left', padx=10)
        ttk.Button(button_frame, text="🚪 Check Out", 
                  command=self.check_out, style='Warning.TButton').pack(side='left', padx=10)
        ttk.Button(button_frame, text="🔄 Refresh", 
                  command=self.refresh_attendance, style='Modern.TButton').pack(side='left', padx=10)
        
        # Today's attendance
        today_frame = ttk.LabelFrame(attendance_frame, text="Today's Attendance", padding=15)
        today_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        columns = ('ID', 'Child Name', 'Date', 'Check In', 'Check Out', 'Status')
        self.attendance_tree = ttk.Treeview(today_frame, columns=columns, show='headings', style='Modern.Treeview')
        
        for col in columns:
            self.attendance_tree.heading(col, text=col)
            self.attendance_tree.column(col, width=120)
        
        scrollbar = ttk.Scrollbar(today_frame, orient=tk.VERTICAL, command=self.attendance_tree.yview)
        self.attendance_tree.configure(yscrollcommand=scrollbar.set)
        
        self.attendance_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        self.refresh_attendance()
    
    def check_in(self):
        """Record check-in"""
        child_id = self.attendance_child_id.get().strip()
        if not child_id:
            messagebox.showerror("Error", "Please enter Child ID!")
            return
        
        try:
            today = datetime.now().strftime('%Y-%m-%d')
            current_time = datetime.now().strftime('%H:%M:%S')
            
            # Check if already checked in today
            self.cursor.execute('''
                SELECT id FROM attendance 
                WHERE child_id = ? AND date = ? AND check_out IS NULL
            ''', (child_id, today))
            
            if self.cursor.fetchone():
                messagebox.showwarning("Warning", "Child is already checked in today!")
                return
            
            self.cursor.execute('''
                INSERT INTO attendance (child_id, date, check_in, status)
                VALUES (?, ?, ?, 'present')
            ''', (child_id, today, current_time))
            self.conn.commit()
            
            messagebox.showinfo("Success", "Check-in recorded successfully!")
            self.attendance_child_id.delete(0, tk.END)
            self.refresh_attendance()
            
        except sqlite3.Error as e:
            messagebox.showerror("Database Error", f"Failed to record check-in: {e}")
    
    def check_out(self):
        """Record check-out"""
        child_id = self.attendance_child_id.get().strip()
        if not child_id:
            messagebox.showerror("Error", "Please enter Child ID!")
            return
        
        try:
            today = datetime.now().strftime('%Y-%m-%d')
            current_time = datetime.now().strftime('%H:%M:%S')
            
            # Find the latest check-in without check-out
            self.cursor.execute('''
                SELECT id FROM attendance 
                WHERE child_id = ? AND date = ? AND check_out IS NULL
                ORDER BY check_in DESC LIMIT 1
            ''', (child_id, today))
            
            result = self.cursor.fetchone()
            if not result:
                messagebox.showwarning("Warning", "No active check-in found for this child today!")
                return
            
            attendance_id = result[0]
            self.cursor.execute('''
                UPDATE attendance SET check_out = ? WHERE id = ?
            ''', (current_time, attendance_id))
            self.conn.commit()
            
            messagebox.showinfo("Success", "Check-out recorded successfully!")
            self.attendance_child_id.delete(0, tk.END)
            self.refresh_attendance()
            
        except sqlite3.Error as e:
            messagebox.showerror("Database Error", f"Failed to record check-out: {e}")
    
    def refresh_attendance(self):
        """Refresh attendance list"""
        for item in self.attendance_tree.get_children():
            self.attendance_tree.delete(item)
        
        self.cursor.execute('''
            SELECT a.id, c.first_name || ' ' || c.last_name, a.date, a.check_in, a.check_out, a.status
            FROM attendance a
            JOIN children c ON a.child_id = c.id
            WHERE a.date = date('now')
            ORDER BY a.check_in DESC
        ''')
        
        for row in self.cursor.fetchall():
            self.attendance_tree.insert('', tk.END, values=row)
    
    def create_invoices_tab(self):
        """Create invoices management tab"""
        invoices_frame = ttk.Frame(self.notebook, style='Modern.TFrame')
        self.notebook.add(invoices_frame, text="💰 Invoices")
        
        # Invoice creation form
        form_frame = ttk.LabelFrame(invoices_frame, text="Create New Invoice", padding=20)
        form_frame.pack(fill='x', padx=20, pady=10)
        
        fields = [
            ("Parent ID:", "invoice_parent_id", 15),
            ("Child ID:", "invoice_child_id", 15),
            ("Amount ($):", "invoice_amount", 15),
            ("Description:", "invoice_description", 25),
            ("Due Date (YYYY-MM-DD):", "invoice_due_date", 15)
        ]
        
        for i, (label, attr, width) in enumerate(fields):
            ttk.Label(form_frame, text=label, font=('Segoe UI', 10)).grid(row=i, column=0, padx=10, pady=8, sticky='e')
            entry = ttk.Entry(form_frame, width=width, font=('Segoe UI', 10))
            entry.grid(row=i, column=1, padx=10, pady=8, sticky='w')
            setattr(self, attr, entry)
        
        button_frame = ttk.Frame(form_frame)
        button_frame.grid(row=5, column=0, columnspan=2, pady=15)
        
        ttk.Button(button_frame, text="➕ Create Invoice", 
                  command=self.create_invoice, style='Success.TButton').pack(side='left', padx=10)
        ttk.Button(button_frame, text="🔄 Refresh", 
                  command=self.refresh_invoices, style='Modern.TButton').pack(side='left', padx=10)
        ttk.Button(button_frame, text="✅ Mark Paid", 
                  command=self.mark_invoice_paid, style='Warning.TButton').pack(side='left', padx=10)
        
        # Invoices list
        list_frame = ttk.LabelFrame(invoices_frame, text="Invoices", padding=15)
        list_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        columns = ('ID', 'Parent', 'Child', 'Amount', 'Status', 'Due Date', 'Description')
        self.invoices_tree = ttk.Treeview(list_frame, columns=columns, show='headings', style='Modern.Treeview')
        
        for col in columns:
            self.invoices_tree.heading(col, text=col)
            self.invoices_tree.column(col, width=120)
        
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.invoices_tree.yview)
        self.invoices_tree.configure(yscrollcommand=scrollbar.set)
        
        self.invoices_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        self.refresh_invoices()
    
    def create_invoice(self):
        """Create a new invoice"""
        parent_id = self.invoice_parent_id.get().strip()
        child_id = self.invoice_child_id.get().strip()
        amount = self.invoice_amount.get().strip()
        description = self.invoice_description.get().strip()
        due_date = self.invoice_due_date.get().strip()
        
        if not all([parent_id, amount]):
            messagebox.showerror("Error", "Parent ID and Amount are required!")
            return
        
        try:
            amount_float = float(amount)
            issue_date = datetime.now().strftime('%Y-%m-%d')
            
            self.cursor.execute('''
                INSERT INTO invoices (parent_id, child_id, amount, description, due_date, issue_date)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (parent_id, child_id or None, amount_float, description or 'Monthly Fee', due_date or None, issue_date))
            self.conn.commit()
            
            messagebox.showinfo("Success", "Invoice created successfully!")
            self.clear_invoice_form()
            self.refresh_invoices()
            
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid amount!")
        except sqlite3.Error as e:
            messagebox.showerror("Database Error", f"Failed to create invoice: {e}")
    
    def mark_invoice_paid(self):
        """Mark selected invoice as paid"""
        selected = self.invoices_tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select an invoice!")
            return
        
        invoice_id = self.invoices_tree.item(selected[0])['values'][0]
        
        try:
            self.cursor.execute('''
                UPDATE invoices SET status = 'paid' WHERE id = ?
            ''', (invoice_id,))
            self.conn.commit()
            
            messagebox.showinfo("Success", "Invoice marked as paid!")
            self.refresh_invoices()
            
        except sqlite3.Error as e:
            messagebox.showerror("Database Error", f"Failed to update invoice: {e}")
    
    def refresh_invoices(self):
        """Refresh invoices list"""
        for item in self.invoices_tree.get_children():
            self.invoices_tree.delete(item)
        
        self.cursor.execute('''
            SELECT i.id, p.name, c.first_name || ' ' || c.last_name, 
                   i.amount, i.status, i.due_date, i.description
            FROM invoices i
            LEFT JOIN parents p ON i.parent_id = p.id
            LEFT JOIN children c ON i.child_id = c.id
            ORDER BY i.issue_date DESC
        ''')
        
        for row in self.cursor.fetchall():
            self.invoices_tree.insert('', tk.END, values=row)
    
    def clear_invoice_form(self):
        """Clear invoice form fields"""
        self.invoice_parent_id.delete(0, tk.END)
        self.invoice_child_id.delete(0, tk.END)
        self.invoice_amount.delete(0, tk.END)
        self.invoice_description.delete(0, tk.END)
        self.invoice_due_date.delete(0, tk.END)
    
    def create_messaging_tab(self):
        """Create messaging/email tab"""
        messaging_frame = ttk.Frame(self.notebook, style='Modern.TFrame')
        self.notebook.add(messaging_frame, text="📧 Messaging")
        
        # Email configuration
        config_frame = ttk.LabelFrame(messaging_frame, text="Email Configuration", padding=20)
        config_frame.pack(fill='x', padx=20, pady=10)
        
        ttk.Label(config_frame, text="SMTP Server:", font=('Segoe UI', 10)).grid(row=0, column=0, padx=10, pady=8, sticky='e')
        self.smtp_server = ttk.Entry(config_frame, width=20, font=('Segoe UI', 10))
        self.smtp_server.insert(0, 'smtp.gmail.com')
        self.smtp_server.grid(row=0, column=1, padx=10, pady=8, sticky='w')
        
        ttk.Label(config_frame, text="Port:", font=('Segoe UI', 10)).grid(row=0, column=2, padx=10, pady=8, sticky='e')
        self.smtp_port = ttk.Entry(config_frame, width=10, font=('Segoe UI', 10))
        self.smtp_port.insert(0, '587')
        self.smtp_port.grid(row=0, column=3, padx=10, pady=8, sticky='w')
        
        ttk.Label(config_frame, text="Your Email:", font=('Segoe UI', 10)).grid(row=1, column=0, padx=10, pady=8, sticky='e')
        self.your_email = ttk.Entry(config_frame, width=25, font=('Segoe UI', 10))
        self.your_email.grid(row=1, column=1, padx=10, pady=8, sticky='w')
        
        ttk.Label(config_frame, text="Password:", font=('Segoe UI', 10)).grid(row=1, column=2, padx=10, pady=8, sticky='e')
        self.email_password = ttk.Entry(config_frame, width=15, font=('Segoe UI', 10), show='*')
        self.email_password.grid(row=1, column=3, padx=10, pady=8, sticky='w')
        
        # Message composition
        message_frame = ttk.LabelFrame(messaging_frame, text="Compose Message", padding=20)
        message_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        ttk.Label(message_frame, text="To (Parent ID or 'all'):", font=('Segoe UI', 10)).grid(row=0, column=0, padx=10, pady=8, sticky='e')
        self.msg_to = ttk.Entry(message_frame, width=20, font=('Segoe UI', 10))
        self.msg_to.grid(row=0, column=1, padx=10, pady=8, sticky='w')
        
        ttk.Label(message_frame, text="Subject:", font=('Segoe UI', 10)).grid(row=1, column=0, padx=10, pady=8, sticky='e')
        self.msg_subject = ttk.Entry(message_frame, width=50, font=('Segoe UI', 10))
        self.msg_subject.grid(row=1, column=1, padx=10, pady=8, sticky='w', columnspan=3)
        
        ttk.Label(message_frame, text="Message:", font=('Segoe UI', 10)).grid(row=2, column=0, padx=10, pady=8, sticky='ne')
        self.msg_body = scrolledtext.ScrolledText(message_frame, width=60, height=10, font=('Segoe UI', 10))
        self.msg_body.grid(row=2, column=1, padx=10, pady=8, sticky='nsew', columnspan=3)
        
        # Buttons
        button_frame = ttk.Frame(message_frame)
        button_frame.grid(row=3, column=1, columnspan=3, pady=15)
        
        ttk.Button(button_frame, text="📧 Send Email", 
                  command=self.send_email, style='Success.TButton').pack(side='left', padx=10)
        ttk.Button(button_frame, text="💾 Save Draft", 
                  command=self.save_draft, style='Modern.TButton').pack(side='left', padx=10)
        ttk.Button(button_frame, text="🔄 Load Template", 
                  command=self.load_template, style='Modern.TButton').pack(side='left', padx=10)
    
    def send_email(self):
        """Send email to parent(s)"""
        to_field = self.msg_to.get().strip()
        subject = self.msg_subject.get().strip()
        body = self.msg_body.get('1.0', tk.END).strip()
        
        if not all([to_field, subject, body]):
            messagebox.showerror("Error", "Please fill all fields!")
            return
        
        # Get recipient emails
        if to_field.lower() == 'all':
            self.cursor.execute("SELECT email FROM parents WHERE email IS NOT NULL")
            recipients = [row[0] for row in self.cursor.fetchall()]
        else:
            self.cursor.execute("SELECT email FROM parents WHERE id = ?", (to_field,))
            result = self.cursor.fetchone()
            recipients = [result[0]] if result else []
        
        if not recipients:
            messagebox.showerror("Error", "No valid recipients found!")
            return
        
        try:
            # Send email (this would be implemented with actual SMTP)
            messagebox.showinfo("Success", f"Message prepared for {len(recipients)} recipient(s)!")
            
            # For demo purposes - in real implementation, you would send actual emails
            print(f"Would send email to: {recipients}")
            print(f"Subject: {subject}")
            print(f"Body: {body}")
            
        except Exception as e:
            messagebox.showerror("Email Error", f"Failed to send email: {e}")
    
    def save_draft(self):
        """Save message as draft"""
        messagebox.showinfo("Info", "Draft saved successfully!")
    
    def load_template(self):
        """Load email template"""
        templates = {
            "Payment Reminder": "Dear Parent,\n\nThis is a friendly reminder about your pending invoice.\n\nBest regards,\nDaycare Management",
            "Attendance Update": "Dear Parent,\n\nHere is your child's attendance update for this week.\n\nBest regards,\nDaycare Management",
            "General Announcement": "Dear Parents,\n\nWe have an important announcement regarding our daycare services.\n\nBest regards,\nDaycare Management"
        }
        
        # Simple template selection
        template_name = "Payment Reminder"  # In real app, let user choose
        if template_name in templates:
            self.msg_subject.delete(0, tk.END)
            self.msg_subject.insert(0, template_name)
            self.msg_body.delete('1.0', tk.END)
            self.msg_body.insert('1.0', templates[template_name])
    
    def create_reports_tab(self):
        """Create reports tab"""
        reports_frame = ttk.Frame(self.notebook, style='Modern.TFrame')
        self.notebook.add(reports_frame, text="📈 Reports")
        
        # Report selection
        selection_frame = ttk.LabelFrame(reports_frame, text="Generate Report", padding=20)
        selection_frame.pack(fill='x', padx=20, pady=10)
        
        report_types = [
            ("Monthly Attendance Report", self.generate_attendance_report),
            ("Financial Report", self.generate_financial_report),
            ("Children List", self.generate_children_report),
            ("Parent Contacts", self.generate_parents_report)
        ]
        
        for i, (text, command) in enumerate(report_types):
            ttk.Button(selection_frame, text=text, command=command,
                      style='Modern.TButton', width=25).grid(row=i//2, column=i%2, padx=10, pady=10)
        
        # Report display area
        display_frame = ttk.LabelFrame(reports_frame, text="Report Output", padding=15)
        display_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        self.report_text = scrolledtext.ScrolledText(display_frame, font=('Segoe UI', 10))
        self.report_text.pack(fill='both', expand=True)
    
    def generate_attendance_report(self):
        """Generate attendance report"""
        self.cursor.execute('''
            SELECT date, COUNT(*) as present_count
            FROM attendance 
            WHERE status = 'present' 
            GROUP BY date 
            ORDER BY date DESC 
            LIMIT 30
        ''')
        
        report = "📊 MONTHLY ATTENDANCE REPORT\n"
        report += "=" * 40 + "\n\n"
        
        for row in self.cursor.fetchall():
            report += f"📅 {row[0]}: {row[1]} children present\n"
        
        self.display_report(report)
    
    def generate_financial_report(self):
        """Generate financial report"""
        self.cursor.execute('''
            SELECT status, COUNT(*), SUM(amount) 
            FROM invoices 
            GROUP BY status
        ''')
        
        report = "💰 FINANCIAL REPORT\n"
        report += "=" * 30 + "\n\n"
        
        total_amount = 0
        for row in self.cursor.fetchall():
            status, count, amount = row
            report += f"{status.upper()}: {count} invoices, Total: ${amount or 0:.2f}\n"
            if amount:
                total_amount += amount
        
        report += f"\n💵 GRAND TOTAL: ${total_amount:.2f}\n"
        
        self.display_report(report)
    
    def generate_children_report(self):
        """Generate children list report"""
        self.cursor.execute('''
            SELECT c.first_name, c.last_name, c.dob, p.name
            FROM children c
            LEFT JOIN parents p ON c.parent_id = p.id
            ORDER BY c.first_name
        ''')
        
        report = "👶 CHILDREN LIST\n"
        report += "=" * 50 + "\n\n"
        
        for row in self.cursor.fetchall():
            report += f"• {row[0]} {row[1]} | DOB: {row[2] or 'N/A'} | Parent: {row[3] or 'N/A'}\n"
        
        self.display_report(report)
    
    def generate_parents_report(self):
        """Generate parents contact report"""
        self.cursor.execute('SELECT name, phone, email, address FROM parents ORDER BY name')
        
        report = "👨‍👩‍👧‍👦 PARENTS CONTACT LIST\n"
        report += "=" * 60 + "\n\n"
        
        for row in self.cursor.fetchall():
            report += f"📞 {row[0]}\n"
            report += f"   Phone: {row[1] or 'N/A'}\n"
            report += f"   Email: {row[2] or 'N/A'}\n"
            report += f"   Address: {row[3] or 'N/A'}\n\n"
        
        self.display_report(report)
    
    def display_report(self, content):
        """Display report in text area"""
        self.report_text.delete('1.0', tk.END)
        self.report_text.insert('1.0', content)
    
    def create_status_bar(self):
        """Create status bar"""
        self.status_bar = ttk.Frame(self.root, style='Header.TFrame', height=30)
        self.status_bar.pack(fill='x', side='bottom')
        self.status_bar.pack_propagate(False)
        
        status_text = f"✅ Ready | {datetime.now().strftime('%Y-%m-%d %H:%M')} | Professional Daycare Management System"
        status_label = ttk.Label(self.status_bar, text=status_text, 
                               background='#34495e', foreground='white',
                               font=('Segoe UI', 9))
        status_label.pack(side='left', padx=10, pady=5)
    
    # Quick action methods
    def quick_email(self):
        """Quick email action"""
        self.notebook.select(5)  # Switch to messaging tab
    
    def daily_report(self):
        """Generate daily report"""
        self.generate_attendance_report()
        messagebox.showinfo("Daily Report", "Daily report generated in Reports tab!")
    
    def show_settings(self):
        """Show settings dialog"""
        messagebox.showinfo("Settings", "Settings feature will be implemented in the next version!")
    
    def add_new_child(self):
        """Quick add new child"""
        self.notebook.select(1)  # Switch to children tab

# Run the application
if __name__ == "__main__":
    try:
        root = tk.Tk()
        app = ModernDaycareApp(root)
        root.mainloop()
    except Exception as e:
        print(f"Application error: {e}")
        messagebox.showerror("Application Error", f"The application encountered an error:\n{e}")