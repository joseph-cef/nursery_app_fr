# children_tab.py
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
                               QTableView, QHeaderView, QLineEdit, QLabel, 
                               QDateEdit, QComboBox, QMessageBox, QDialog, 
                               QDialogButtonBox, QFormLayout)
from PySide6.QtSql import QSqlTableModel, QSqlQuery
from PySide6.QtCore import Qt, QDate
from base_tab import BaseTab

class ChildrenTab(BaseTab):
    def __init__(self):
        columns = ["ID", "First Name", "Last Name", "Date of Birth", "Parent ID"]
        super().__init__("children", columns)
        self.setup_custom_ui()
        
    def setup_custom_ui(self):
        # إضافة عناصر واجهة المستخدم الإضافية
        form_layout = QHBoxLayout()
        
        # حقول الإدخال
        self.first_name_edit = QLineEdit()
        self.first_name_edit.setPlaceholderText("First Name")
        
        self.last_name_edit = QLineEdit()
        self.last_name_edit.setPlaceholderText("Last Name")
        
        self.dob_edit = QDateEdit()
        self.dob_edit.setDate(QDate.currentDate())
        self.dob_edit.setCalendarPopup(True)
        
        self.parent_combo = QComboBox()
        self.load_parents()
        
        # أزرار الإجراءات
        self.add_btn = QPushButton("Add Child")
        self.add_btn.setProperty("styleClass", "success")
        self.add_btn.clicked.connect(self.add_child)
        
        self.edit_btn = QPushButton("Edit Child")
        self.edit_btn.setProperty("styleClass", "warning")
        self.edit_btn.clicked.connect(self.edit_child)
        
        self.delete_btn = QPushButton("Delete Child")
        self.delete_btn.setProperty("styleClass", "danger")
        self.delete_btn.clicked.connect(self.delete_child)
        
        # إضافة إلى التخطيط
        form_layout.addWidget(QLabel("First Name:"))
        form_layout.addWidget(self.first_name_edit)
        form_layout.addWidget(QLabel("Last Name:"))
        form_layout.addWidget(self.last_name_edit)
        form_layout.addWidget(QLabel("Date of Birth:"))
        form_layout.addWidget(self.dob_edit)
        form_layout.addWidget(QLabel("Parent:"))
        form_layout.addWidget(self.parent_combo)
        
        button_layout = QHBoxLayout()
        button_layout.addWidget(self.add_btn)
        button_layout.addWidget(self.edit_btn)
        button_layout.addWidget(self.delete_btn)
        
        # إدخال التخطيطات في التخطيط الرئيسي
        main_layout = self.layout()
        main_layout.insertLayout(1, form_layout)
        main_layout.insertLayout(2, button_layout)
        
    def load_parents(self):
        """تحميل قائمة الآباء"""
        self.parent_combo.clear()
        self.parent_combo.addItem("None", 0)
        
        query = QSqlQuery()
        query.exec("SELECT id, name FROM parents ORDER BY name")
        
        while query.next():
            parent_id = query.value(0)
            parent_name = query.value(1)
            self.parent_combo.addItem(parent_name, parent_id)
            
    def add_child(self):
        """إضافة طفل جديد"""
        first_name = self.first_name_edit.text().strip()
        last_name = self.last_name_edit.text().strip()
        dob = self.dob_edit.date().toString("yyyy-MM-dd")
        parent_id = self.parent_combo.currentData()
        
        if not first_name:
            QMessageBox.warning(self, "Warning", "First name is required!")
            return
            
        query = QSqlQuery()
        query.prepare("""
            INSERT INTO children (first_name, last_name, dob, parent_id) 
            VALUES (?, ?, ?, ?)
        """)
        query.addBindValue(first_name)
        query.addBindValue(last_name)
        query.addBindValue(dob)
        query.addBindValue(parent_id if parent_id != 0 else None)
        
        if query.exec():
            QMessageBox.information(self, "Success", "Child added successfully!")
            self.refresh_data()
            self.clear_form()
        else:
            QMessageBox.critical(self, "Error", "Failed to add child!")
            
    def edit_child(self):
        """تعديل بيانات الطفل"""
        current_index = self.table_view.currentIndex()
        if not current_index.isValid():
            QMessageBox.warning(self, "Warning", "Please select a child to edit!")
            return
            
        row = current_index.row()
        child_id = self.model.data(self.model.index(row, 0))
        
        dialog = EditChildDialog(child_id, self)
        if dialog.exec() == QDialog.Accepted:
            self.refresh_data()
            
    def delete_child(self):
        """حذف الطفل"""
        current_index = self.table_view.currentIndex()
        if not current_index.isValid():
            QMessageBox.warning(self, "Warning", "Please select a child to delete!")
            return
            
        row = current_index.row()
        child_id = self.model.data(self.model.index(row, 0))
        child_name = self.model.data(self.model.index(row, 1))
        
        reply = QMessageBox.question(
            self, "Confirm Delete", 
            f"Are you sure you want to delete {child_name}?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            query = QSqlQuery()
            query.prepare("DELETE FROM children WHERE id = ?")
            query.addBindValue(child_id)
            
            if query.exec():
                QMessageBox.information(self, "Success", "Child deleted successfully!")
                self.refresh_data()
            else:
                QMessageBox.critical(self, "Error", "Failed to delete child!")
                
    def clear_form(self):
        """مسح حقول النموذج"""
        self.first_name_edit.clear()
        self.last_name_edit.clear()
        self.dob_edit.setDate(QDate.currentDate())
        self.parent_combo.setCurrentIndex(0)

class EditChildDialog(QDialog):
    def __init__(self, child_id, parent=None):
        super().__init__(parent)
        self.child_id = child_id
        self.setup_ui()
        self.load_data()
        
    def setup_ui(self):
        self.setWindowTitle("Edit Child")
        self.setModal(True)
        self.resize(400, 300)
        
        layout = QFormLayout(self)
        
        self.first_name_edit = QLineEdit()
        self.last_name_edit = QLineEdit()
        self.dob_edit = QDateEdit()
        self.dob_edit.setCalendarPopup(True)
        self.parent_combo = QComboBox()
        self.load_parents()
        
        layout.addRow("First Name:", self.first_name_edit)
        layout.addRow("Last Name:", self.last_name_edit)
        layout.addRow("Date of Birth:", self.dob_edit)
        layout.addRow("Parent:", self.parent_combo)
        
        buttons = QDialogButtonBox(
            QDialogButtonBox.Ok | QDialogButtonBox.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        
        layout.addRow(buttons)
        
    def load_parents(self):
        """تحميل قائمة الآباء"""
        self.parent_combo.clear()
        self.parent_combo.addItem("None", 0)
        
        query = QSqlQuery()
        query.exec("SELECT id, name FROM parents ORDER BY name")
        
        while query.next():
            parent_id = query.value(0)
            parent_name = query.value(1)
            self.parent_combo.addItem(parent_name, parent_id)
            
    def load_data(self):
        """تحميل بيانات الطفل"""
        query = QSqlQuery()
        query.prepare("SELECT first_name, last_name, dob, parent_id FROM children WHERE id = ?")
        query.addBindValue(self.child_id)
        
        if query.exec() and query.next():
            self.first_name_edit.setText(query.value(0))
            self.last_name_edit.setText(query.value(1))
            
            dob = QDate.fromString(query.value(2), "yyyy-MM-dd")
            if dob.isValid():
                self.dob_edit.setDate(dob)
                
            parent_id = query.value(3)
            if parent_id:
                index = self.parent_combo.findData(parent_id)
                if index >= 0:
                    self.parent_combo.setCurrentIndex(index)
                    
    def accept(self):
        """حفظ التعديلات"""
        first_name = self.first_name_edit.text().strip()
        if not first_name:
            QMessageBox.warning(self, "Warning", "First name is required!")
            return
            
        last_name = self.last_name_edit.text().strip()
        dob = self.dob_edit.date().toString("yyyy-MM-dd")
        parent_id = self.parent_combo.currentData()
        
        query = QSqlQuery()
        query.prepare("""
            UPDATE children 
            SET first_name = ?, last_name = ?, dob = ?, parent_id = ?
            WHERE id = ?
        """)
        query.addBindValue(first_name)
        query.addBindValue(last_name)
        query.addBindValue(dob)
        query.addBindValue(parent_id if parent_id != 0 else None)
        query.addBindValue(self.child_id)
        
        if query.exec():
            super().accept()
        else:
            QMessageBox.critical(self, "Error", "Failed to update child!")