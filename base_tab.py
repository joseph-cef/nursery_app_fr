# base_tab.py
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QTableView, QHeaderView
from PySide6.QtSql import QSqlTableModel, QSqlDatabase, QSqlQuery
from PySide6.QtCore import Qt

class BaseTab(QWidget):
    def __init__(self, table_name, columns):
        super().__init__()
        self.table_name = table_name
        self.columns = columns
        self.model = None
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout(self)
        
        # زر التحديث
        self.refresh_btn = QPushButton("Refresh")
        # استخدم setProperty لتطبيق نمط مخصص يتوافق مع QSS (styleClass)
        self.refresh_btn.setProperty("styleClass", "success")
        self.refresh_btn.clicked.connect(self.refresh_data)
        
        # نموذج البيانات
        self.table_view = QTableView()
        self.setup_model()
        
        # تخطيط الأزرار
        button_layout = QHBoxLayout()
        button_layout.addWidget(self.refresh_btn)
        button_layout.addStretch()
        
        layout.addLayout(button_layout)
        layout.addWidget(self.table_view)
        
    def setup_model(self):
        """إعداد نموذج البيانات"""
        self.model = QSqlTableModel(self)
        self.model.setTable(self.table_name)
        
        # تعيين أسماء الأعمدة
        for i, column in enumerate(self.columns):
            self.model.setHeaderData(i, Qt.Horizontal, column)
            
        self.model.select()
        self.table_view.setModel(self.model)
        
        # ضبط إعدادات الجدول
        self.table_view.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table_view.setAlternatingRowColors(True)
        self.table_view.setSelectionBehavior(QTableView.SelectRows)
        
    def refresh_data(self):
        """تحديث البيانات"""
        if self.model:
            self.model.select()