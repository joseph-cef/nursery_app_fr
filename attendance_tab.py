# attendance_tab.py
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
                               QTableView, QHeaderView, QLineEdit, QLabel, 
                               QDateEdit, QComboBox, QMessageBox, QGroupBox)
from PySide6.QtSql import QSqlTableModel, QSqlQuery
from PySide6.QtCore import Qt, QDate, QTime
from datetime import datetime
from base_tab import BaseTab

class AttendanceTab(BaseTab):
    def __init__(self):
        columns = ["ID", "Child ID", "Date", "Check In", "Check Out"]
        super().__init__("attendance", columns)
        self.setup_custom_ui()
        
    def setup_custom_ui(self):
        # إنشاء مجموعة للتحكم في الحضور
        control_group = QGroupBox("Attendance Control")
        control_layout = QHBoxLayout(control_group)
        
        # حقول الإدخال
        self.child_combo = QComboBox()
        self.load_children()
        
        self.date_edit = QDateEdit()
        self.date_edit.setDate(QDate.currentDate())
        self.date_edit.setCalendarPopup(True)
        
        # أزرار الإجراءات
        self.checkin_btn = QPushButton("Check In")
        self.checkin_btn.setProperty("styleClass", "success")
        self.checkin_btn.clicked.connect(self.check_in)
        
        self.checkout_btn = QPushButton("Check Out")
        self.checkout_btn.setProperty("styleClass", "warning")
        self.checkout_btn.clicked.connect(self.check_out)
        
        self.delete_btn = QPushButton("Delete Record")
        self.delete_btn.setProperty("styleClass", "danger")
        self.delete_btn.clicked.connect(self.delete_record)
        
        # إضافة إلى التخطيط
        control_layout.addWidget(QLabel("Child:"))
        control_layout.addWidget(self.child_combo)
        control_layout.addWidget(QLabel("Date:"))
        control_layout.addWidget(self.date_edit)
        control_layout.addWidget(self.checkin_btn)
        control_layout.addWidget(self.checkout_btn)
        control_layout.addWidget(self.delete_btn)
        
        # إدخال التخطيطات في التخطيط الرئيسي
        main_layout = self.layout()
        main_layout.insertWidget(1, control_group)
        
    def load_children(self):
        """تحميل قائمة الأطفال"""
        self.child_combo.clear()
        
        query = QSqlQuery()
        query.exec("""
            SELECT c.id, c.first_name, c.last_name 
            FROM children c 
            ORDER BY c.first_name, c.last_name
        """)
        
        while query.next():
            child_id = query.value(0)
            child_name = f"{query.value(1)} {query.value(2)}"
            self.child_combo.addItem(child_name, child_id)
            
    def check_in(self):
        """تسجيل الحضور"""
        child_id = self.child_combo.currentData()
        if not child_id:
            QMessageBox.warning(self, "Warning", "Please select a child!")
            return
            
        date = self.date_edit.date().toString("yyyy-MM-dd")
        time = QTime.currentTime().toString("HH:mm:ss")
        
        # التحقق من عدم وجود تسجيل حضور مسبق لنفس اليوم
        query = QSqlQuery()
        query.prepare("""
            SELECT id FROM attendance 
            WHERE child_id = ? AND date = ? AND check_out IS NULL
        """)
        query.addBindValue(child_id)
        query.addBindValue(date)
        
        if query.exec() and query.next():
            QMessageBox.warning(self, "Warning", "This child already has an open check-in for today!")
            return
            
        query.prepare("""
            INSERT INTO attendance (child_id, date, check_in) 
            VALUES (?, ?, ?)
        """)
        query.addBindValue(child_id)
        query.addBindValue(date)
        query.addBindValue(time)
        
        if query.exec():
            QMessageBox.information(self, "Success", "Check-in recorded successfully!")
            self.refresh_data()
        else:
            QMessageBox.critical(self, "Error", "Failed to record check-in!")
            
    def check_out(self):
        """تسجيل الانصراف"""
        child_id = self.child_combo.currentData()
        if not child_id:
            QMessageBox.warning(self, "Warning", "Please select a child!")
            return
            
        date = self.date_edit.date().toString("yyyy-MM-dd")
        time = QTime.currentTime().toString("HH:mm:ss")
        
        # البحث عن تسجيل حضور مفتوح
        query = QSqlQuery()
        query.prepare("""
            SELECT id FROM attendance 
            WHERE child_id = ? AND date = ? AND check_out IS NULL
            ORDER BY id DESC LIMIT 1
        """)
        query.addBindValue(child_id)
        query.addBindValue(date)
        
        if not query.exec() or not query.next():
            QMessageBox.warning(self, "Warning", "No open check-in found for this child!")
            return
            
        record_id = query.value(0)
        
        query.prepare("UPDATE attendance SET check_out = ? WHERE id = ?")
        query.addBindValue(time)
        query.addBindValue(record_id)
        
        if query.exec():
            QMessageBox.information(self, "Success", "Check-out recorded successfully!")
            self.refresh_data()
        else:
            QMessageBox.critical(self, "Error", "Failed to record check-out!")
            
    def delete_record(self):
        """حذف سجل الحضور"""
        current_index = self.table_view.currentIndex()
        if not current_index.isValid():
            QMessageBox.warning(self, "Warning", "Please select a record to delete!")
            return
            
        row = current_index.row()
        record_id = self.model.data(self.model.index(row, 0))
        
        reply = QMessageBox.question(
            self, "Confirm Delete", 
            "Are you sure you want to delete this attendance record?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            query = QSqlQuery()
            query.prepare("DELETE FROM attendance WHERE id = ?")
            query.addBindValue(record_id)
            
            if query.exec():
                QMessageBox.information(self, "Success", "Record deleted successfully!")
                self.refresh_data()
            else:
                QMessageBox.critical(self, "Error", "Failed to delete record!")