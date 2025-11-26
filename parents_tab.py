# parents_tab.py
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
                               QTableView, QHeaderView, QLineEdit, QLabel, 
                               QMessageBox, QDialog, QDialogButtonBox, QFormLayout,
                               QTextEdit)
from PySide6.QtSql import QSqlTableModel, QSqlQuery
from PySide6.QtCore import Qt
from base_tab import BaseTab

class ParentsTab(BaseTab):
    def __init__(self):
        columns = ["ID", "Name", "Phone", "Email", "Address"]
        super().__init__("parents", columns)
        self.setup_custom_ui()
        
    def setup_custom_ui(self):
        # إضافة عناصر واجهة المستخدم الإضافية
        form_layout = QHBoxLayout()
        
        # حقول الإدخال
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("Full Name")
        
        self.phone_edit = QLineEdit()
        self.phone_edit.setPlaceholderText("Phone Number")
        
        self.email_edit = QLineEdit()
        self.email_edit.setPlaceholderText("Email Address")
        
        self.address_edit = QLineEdit()
        self.address_edit.setPlaceholderText("Address")
        
        # أزرار الإجراءات
        self.add_btn = QPushButton("Add Parent")
        self.add_btn.setProperty("styleClass", "success")
        self.add_btn.clicked.connect(self.add_parent)
        
        self.edit_btn = QPushButton("Edit Parent")
        self.edit_btn.setProperty("styleClass", "warning")
        self.edit_btn.clicked.connect(self.edit_parent)
        
        self.delete_btn = QPushButton("Delete Parent")
        self.delete_btn.setProperty("styleClass", "danger")
        self.delete_btn.clicked.connect(self.delete_parent)
        
        # إضافة إلى التخطيط
        form_layout.addWidget(QLabel("Name:"))
        form_layout.addWidget(self.name_edit)
        form_layout.addWidget(QLabel("Phone:"))
        form_layout.addWidget(self.phone_edit)
        form_layout.addWidget(QLabel("Email:"))
        form_layout.addWidget(self.email_edit)
        
        button_layout = QHBoxLayout()
        button_layout.addWidget(self.add_btn)
        button_layout.addWidget(self.edit_btn)
        button_layout.addWidget(self.delete_btn)
        
        address_layout = QHBoxLayout()
        address_layout.addWidget(QLabel("Address:"))
        address_layout.addWidget(self.address_edit)
        
        # إدخال التخطيطات في التخطيط الرئيسي
        main_layout = self.layout()
        main_layout.insertLayout(1, form_layout)
        main_layout.insertLayout(2, address_layout)
        main_layout.insertLayout(3, button_layout)
        
    def add_parent(self):
        """إضافة ولي أمر جديد"""
        name = self.name_edit.text().strip()
        phone = self.phone_edit.text().strip()
        email = self.email_edit.text().strip()
        address = self.address_edit.text().strip()
        
        if not name:
            QMessageBox.warning(self, "Warning", "Name is required!")
            return
            
        query = QSqlQuery()
        query.prepare("""
            INSERT INTO parents (name, phone, email, address) 
            VALUES (?, ?, ?, ?)
        """)
        query.addBindValue(name)
        query.addBindValue(phone)
        query.addBindValue(email)
        query.addBindValue(address)
        
        if query.exec():
            QMessageBox.information(self, "Success", "Parent added successfully!")
            self.refresh_data()
            self.clear_form()
        else:
            QMessageBox.critical(self, "Error", "Failed to add parent!")
            
    def edit_parent(self):
        """تعديل بيانات ولي الأمر"""
        current_index = self.table_view.currentIndex()
        if not current_index.isValid():
            QMessageBox.warning(self, "Warning", "Please select a parent to edit!")
            return
            
        row = current_index.row()
        parent_id = self.model.data(self.model.index(row, 0))
        
        dialog = EditParentDialog(parent_id, self)
        if dialog.exec() == QDialog.Accepted:
            self.refresh_data()
            
    def delete_parent(self):
        """حذف ولي الأمر"""
        current_index = self.table_view.currentIndex()
        if not current_index.isValid():
            QMessageBox.warning(self, "Warning", "Please select a parent to delete!")
            return
            
        row = current_index.row()
        parent_id = self.model.data(self.model.index(row, 0))
        parent_name = self.model.data(self.model.index(row, 1))
        
        # التحقق من وجود أطفال مرتبطين
        query = QSqlQuery()
        query.prepare("SELECT COUNT(*) FROM children WHERE parent_id = ?")
        query.addBindValue(parent_id)
        query.exec()
        
        child_count = 0
        if query.next():
            child_count = query.value(0)
            
        warning_msg = f"Are you sure you want to delete {parent_name}?"
        if child_count > 0:
            warning_msg += f"\nThis will also delete {child_count} associated child(ren)!"
        
        reply = QMessageBox.question(
            self, "Confirm Delete", 
            warning_msg,
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            # حذف الأطفال المرتبطين أولاً
            if child_count > 0:
                query.prepare("DELETE FROM children WHERE parent_id = ?")
                query.addBindValue(parent_id)
                query.exec()
                
            # ثم حذف ولي الأمر
            query.prepare("DELETE FROM parents WHERE id = ?")
            query.addBindValue(parent_id)
            
            if query.exec():
                QMessageBox.information(self, "Success", "Parent deleted successfully!")
                self.refresh_data()
            else:
                QMessageBox.critical(self, "Error", "Failed to delete parent!")
                
    def clear_form(self):
        """مسح حقول النموذج"""
        self.name_edit.clear()
        self.phone_edit.clear()
        self.email_edit.clear()
        self.address_edit.clear()

class EditParentDialog(QDialog):
    def __init__(self, parent_id, parent=None):
        super().__init__(parent)
        self.parent_id = parent_id
        self.setup_ui()
        self.load_data()
        
    def setup_ui(self):
        self.setWindowTitle("Edit Parent")
        self.setModal(True)
        self.resize(500, 400)
        
        layout = QFormLayout(self)
        
        self.name_edit = QLineEdit()
        self.phone_edit = QLineEdit()
        self.email_edit = QLineEdit()
        self.address_edit = QTextEdit()
        self.address_edit.setMaximumHeight(100)
        
        layout.addRow("Name:", self.name_edit)
        layout.addRow("Phone:", self.phone_edit)
        layout.addRow("Email:", self.email_edit)
        layout.addRow("Address:", self.address_edit)
        
        buttons = QDialogButtonBox(
            QDialogButtonBox.Ok | QDialogButtonBox.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        
        layout.addRow(buttons)
        
    def load_data(self):
        """تحميل بيانات ولي الأمر"""
        query = QSqlQuery()
        query.prepare("SELECT name, phone, email, address FROM parents WHERE id = ?")
        query.addBindValue(self.parent_id)
        
        if query.exec() and query.next():
            self.name_edit.setText(query.value(0))
            self.phone_edit.setText(query.value(1))
            self.email_edit.setText(query.value(2))
            self.address_edit.setText(query.value(3))
                    
    def accept(self):
        """حفظ التعديلات"""
        name = self.name_edit.text().strip()
        if not name:
            QMessageBox.warning(self, "Warning", "Name is required!")
            return
            
        phone = self.phone_edit.text().strip()
        email = self.email_edit.text().strip()
        address = self.address_edit.toPlainText().strip()
        
        query = QSqlQuery()
        query.prepare("""
            UPDATE parents 
            SET name = ?, phone = ?, email = ?, address = ?
            WHERE id = ?
        """)
        query.addBindValue(name)
        query.addBindValue(phone)
        query.addBindValue(email)
        query.addBindValue(address)
        query.addBindValue(self.parent_id)
        
        if query.exec():
            super().accept()
        else:
            QMessageBox.critical(self, "Error", "Failed to update parent!")