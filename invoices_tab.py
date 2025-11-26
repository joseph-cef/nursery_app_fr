# invoices_tab.py
import os
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
                               QTableView, QHeaderView, QLineEdit, QLabel, 
                               QDateEdit, QComboBox, QMessageBox, QGroupBox,
                               QTextEdit, QDialog, QDialogButtonBox, QFormLayout)
from PySide6.QtSql import QSqlTableModel, QSqlQuery
from PySide6.QtCore import Qt, QDate
from base_tab import BaseTab

class InvoicesTab(BaseTab):
    def __init__(self):
        columns = ["ID", "Parent ID", "Amount", "Status", "Date", "Due Date", "Description"]
        super().__init__("invoices", columns)
        self.setup_custom_ui()
        
    def setup_custom_ui(self):
        # إنشاء مجموعة لإنشاء الفواتير
        invoice_group = QGroupBox("Create Invoice")
        invoice_layout = QVBoxLayout(invoice_group)
        
        form_layout = QHBoxLayout()
        
        # حقول الإدخال
        self.parent_combo = QComboBox()
        self.load_parents()
        
        self.amount_edit = QLineEdit()
        self.amount_edit.setPlaceholderText("0.00")
        
        self.date_edit = QDateEdit()
        self.date_edit.setDate(QDate.currentDate())
        self.date_edit.setCalendarPopup(True)
        
        self.due_date_edit = QDateEdit()
        self.due_date_edit.setDate(QDate.currentDate().addDays(30))
        self.due_date_edit.setCalendarPopup(True)
        
        self.description_edit = QLineEdit()
        self.description_edit.setPlaceholderText("Invoice description")
        
        form_layout.addWidget(QLabel("Parent:"))
        form_layout.addWidget(self.parent_combo)
        form_layout.addWidget(QLabel("Amount:"))
        form_layout.addWidget(self.amount_edit)
        form_layout.addWidget(QLabel("Date:"))
        form_layout.addWidget(self.date_edit)
        form_layout.addWidget(QLabel("Due Date:"))
        form_layout.addWidget(self.due_date_edit)
        
        invoice_layout.addLayout(form_layout)
        
        desc_layout = QHBoxLayout()
        desc_layout.addWidget(QLabel("Description:"))
        desc_layout.addWidget(self.description_edit)
        invoice_layout.addLayout(desc_layout)
        
        # أزرار الإجراءات
        button_layout = QHBoxLayout()
        
        self.create_btn = QPushButton("Create Invoice")
        self.create_btn.setProperty("styleClass", "success")
        self.create_btn.clicked.connect(self.create_invoice)
        
        self.mark_paid_btn = QPushButton("Mark as Paid")
        self.mark_paid_btn.setProperty("styleClass", "warning")
        self.mark_paid_btn.clicked.connect(self.mark_paid)
        
        self.delete_btn = QPushButton("Delete Invoice")
        self.delete_btn.setProperty("styleClass", "danger")
        self.delete_btn.clicked.connect(self.delete_invoice)
        
        self.pdf_btn = QPushButton("Generate PDF")
        self.pdf_btn.setProperty("styleClass", "success")
        self.pdf_btn.clicked.connect(self.generate_pdf)
        
        self.email_btn = QPushButton("Send Email")
        self.email_btn.setProperty("styleClass", "success")
        self.email_btn.clicked.connect(self.send_email)
        
        button_layout.addWidget(self.create_btn)
        button_layout.addWidget(self.mark_paid_btn)
        button_layout.addWidget(self.delete_btn)
        button_layout.addWidget(self.pdf_btn)
        button_layout.addWidget(self.email_btn)
        
        invoice_layout.addLayout(button_layout)
        
        # إدخال التخطيطات في التخطيط الرئيسي
        main_layout = self.layout()
        main_layout.insertWidget(1, invoice_group)
        
    def load_parents(self):
        """تحميل قائمة الآباء"""
        self.parent_combo.clear()
        
        query = QSqlQuery()
        query.exec("SELECT id, name, email FROM parents ORDER BY name")
        
        while query.next():
            parent_id = query.value(0)
            parent_name = query.value(1)
            parent_email = query.value(2)
            display_text = f"{parent_name} ({parent_email})" if parent_email else parent_name
            self.parent_combo.addItem(display_text, parent_id)
            
    def create_invoice(self):
        """إنشاء فاتورة جديدة"""
        parent_id = self.parent_combo.currentData()
        if not parent_id:
            QMessageBox.warning(self, "Warning", "Please select a parent!")
            return
            
        try:
            amount = float(self.amount_edit.text().strip())
        except ValueError:
            QMessageBox.warning(self, "Warning", "Please enter a valid amount!")
            return
            
        date = self.date_edit.date().toString("yyyy-MM-dd")
        due_date = self.due_date_edit.date().toString("yyyy-MM-dd")
        description = self.description_edit.text().strip()
        
        query = QSqlQuery()
        query.prepare("""
            INSERT INTO invoices (parent_id, amount, status, date, due_date, description) 
            VALUES (?, ?, 'unpaid', ?, ?, ?)
        """)
        query.addBindValue(parent_id)
        query.addBindValue(amount)
        query.addBindValue(date)
        query.addBindValue(due_date)
        query.addBindValue(description)
        
        if query.exec():
            QMessageBox.information(self, "Success", "Invoice created successfully!")
            self.refresh_data()
            self.clear_form()
        else:
            QMessageBox.critical(self, "Error", "Failed to create invoice!")
            
    def mark_paid(self):
        """تعليم الفاتورة كمقبوضة"""
        current_index = self.table_view.currentIndex()
        if not current_index.isValid():
            QMessageBox.warning(self, "Warning", "Please select an invoice!")
            return
            
        row = current_index.row()
        invoice_id = self.model.data(self.model.index(row, 0))
        
        query = QSqlQuery()
        query.prepare("UPDATE invoices SET status = 'paid' WHERE id = ?")
        query.addBindValue(invoice_id)
        
        if query.exec():
            QMessageBox.information(self, "Success", "Invoice marked as paid!")
            self.refresh_data()
        else:
            QMessageBox.critical(self, "Error", "Failed to update invoice!")
            
    def delete_invoice(self):
        """حذف الفاتورة"""
        current_index = self.table_view.currentIndex()
        if not current_index.isValid():
            QMessageBox.warning(self, "Warning", "Please select an invoice to delete!")
            return
            
        row = current_index.row()
        invoice_id = self.model.data(self.model.index(row, 0))
        
        reply = QMessageBox.question(
            self, "Confirm Delete", 
            "Are you sure you want to delete this invoice?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            query = QSqlQuery()
            query.prepare("DELETE FROM invoices WHERE id = ?")
            query.addBindValue(invoice_id)
            
            if query.exec():
                QMessageBox.information(self, "Success", "Invoice deleted successfully!")
                self.refresh_data()
            else:
                QMessageBox.critical(self, "Error", "Failed to delete invoice!")
                
    def generate_pdf(self):
        """إنشاء ملف PDF للفاتورة"""
        current_index = self.table_view.currentIndex()
        if not current_index.isValid():
            QMessageBox.warning(self, "Warning", "Please select an invoice to generate PDF!")
            return
            
        row = current_index.row()
        invoice_id = self.model.data(self.model.index(row, 0))
        
        # هذا مكان لإضافة كود إنشاء PDF
        # سنستخدم مكتبة مثل reportlab أو fpdf
        QMessageBox.information(self, "PDF Generation", 
                              f"PDF generation for invoice #{invoice_id} will be implemented in the next version!")
        
    def send_email(self):
        """إرسال الفاتورة عبر البريد الإلكتروني"""
        current_index = self.table_view.currentIndex()
        if not current_index.isValid():
            QMessageBox.warning(self, "Warning", "Please select an invoice to send!")
            return
            
        row = current_index.row()
        invoice_id = self.model.data(self.model.index(row, 0))
        
        # هذا مكان لإضافة كود إرسال البريد الإلكتروني
        # سنستخدم مكتبة مثل smtplib
        QMessageBox.information(self, "Email Sending", 
                              f"Email sending for invoice #{invoice_id} will be implemented in the next version!")
        
    def clear_form(self):
        """مسح حقول النموذج"""
        self.amount_edit.clear()
        self.date_edit.setDate(QDate.currentDate())
        self.due_date_edit.setDate(QDate.currentDate().addDays(30))
        self.description_edit.clear()