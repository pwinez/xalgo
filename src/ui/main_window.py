# -*- coding: utf-8 -*-
import sys
import os
import asyncio
import logging
import qasync
from qasync import asyncSlot
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QLabel, QPushButton, QStackedWidget, QFrame, QSizePolicy
)
from PyQt6.QtCore import Qt, QSize

from src.ui.modules.dashboard_tab import DashboardTab
from src.ui.modules.account_manager_tab import AccountManagerTab
from src.ui.modules.ai_scheduler_tab import AISchedulerTab
from src.ui.modules.auto_engagement_tab import AutoEngagementTab
from src.ui.modules.persona_builder_tab import PersonaBuilderTab
from src.core.service_manager import ServiceManager

logger = logging.getLogger("MainWindow")

class MainWindow(QMainWindow):
    """Pro SaaS Dashboard Root Application Window."""
    def __init__(self):
        super().__init__()
        self.setWindowTitle("X-Algo Core | Otomasyon Kontrol Merkezi")
        self.resize(1200, 800)
        self.setMinimumSize(1000, 700)
        
        # Background Service Management
        self.service_manager = ServiceManager()
        self.service_manager.start_celery_worker()

        # Main Layout (Sidebar + Content Area)
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.main_layout = QHBoxLayout(self.central_widget)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)

        # 1. Sidebar Navigation
        self.setup_sidebar()

        # 2. Main Content Stack
        self.content_stack = QStackedWidget()
        self.content_stack.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.main_layout.addWidget(self.content_stack)

        # 3. Initialize Modules
        self.init_modules()

    def setup_sidebar(self):
        """Builds the left-side navigation menu."""
        self.sidebar = QWidget()
        self.sidebar.setObjectName("Sidebar")
        self.sidebar.setFixedWidth(240)
        self.sidebar_layout = QVBoxLayout(self.sidebar)
        self.sidebar_layout.setContentsMargins(0, 30, 0, 30)
        self.sidebar_layout.setSpacing(10)

        # Brand / Logo area
        brand_lbl = QLabel("X-ALGO PRO")
        brand_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        brand_lbl.setStyleSheet("font-size: 20px; font-weight: 900; color: #58a6ff; letter-spacing: 2.5px; margin-bottom: 30px;")
        self.sidebar_layout.addWidget(brand_lbl)

        # Navigation Buttons
        self.nav_buttons = []
        
        nav_items = [
            ("📊 Genel Bakış", 0),
            ("🤖 Hesap ve Ağ", 1),
            ("📝 AI Planlayıcı", 2),
            ("⚙️ Otonom Etkileşim", 3),
            (" Persona Kurgucu", 4)
        ]

        for text, index in nav_items:
            btn = QPushButton(text)
            btn.setObjectName(f"nav_btn_{index}")
            btn.setProperty("class", "nav-button")
            btn.setCheckable(True)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(lambda checked, idx=index: self.switch_tab(idx))
            
            self.sidebar_layout.addWidget(btn)
            self.nav_buttons.append(btn)

        self.sidebar_layout.addStretch()
        
        # Version Tag
        version_lbl = QLabel("v2.0.0-pronSystem Active")
        version_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        version_lbl.setStyleSheet("color: #30363d; font-size: 10px; font-weight: bold; letter-spacing: 1px;")

        self.sidebar_layout.addWidget(version_lbl)

        self.main_layout.addWidget(self.sidebar)

    def init_modules(self):
        """Instantiates all UI tabs and adds them to the stack."""
        # For now, we inject placeholder widgets until the specific tab files are created
        self.dashboard_tab = DashboardTab()
        self.account_tab = AccountManagerTab()
        self.ai_tab = AISchedulerTab()
        self.auto_tab = AutoEngagementTab()
        self.persona_tab = PersonaBuilderTab()

        self.content_stack.addWidget(self.dashboard_tab)
        self.content_stack.addWidget(self.account_tab)
        self.content_stack.addWidget(self.ai_tab)
        self.content_stack.addWidget(self.auto_tab)
        self.content_stack.addWidget(self.persona_tab)

        # Default to first tab
        self.switch_tab(0)

    def switch_tab(self, index):
        """Handles switching between modules in the StackedWidget."""
        self.content_stack.setCurrentIndex(index)
        
        for i, btn in enumerate(self.nav_buttons):
            if i == index:
                btn.setChecked(True)
                # Force style re-evaluation for dynamic properties
                btn.style().unpolish(btn)
                btn.style().polish(btn)
            else:
                btn.setChecked(False)
                btn.style().unpolish(btn)
                btn.style().polish(btn)

    def closeEvent(self, event):
        """Ensures background processes die with the GUI."""
        self.service_manager.stop_all()
        event.accept()

def launch_gui():
    """Bootstraps the QApplication integrated with Python asyncio via qasync."""
    app = QApplication(sys.argv)
    
    # Global exception handler for unhandled UI exceptions
    def global_exception_handler(exctype, value, tb):
        logger.error(f"Uncaught exception: {value}", exc_info=(exctype, value, tb))
    sys.excepthook = global_exception_handler
    
    # Load Stylesheet
    try:
        with open("src/ui/theme.qss", "r", encoding="utf-8") as f:
            app.setStyleSheet(f.read())
    except Exception as e:
        logger.error(f"Tema yüklenemedi: {e}")

    # Async Event Loop MUST be created and set before MainWindow initializes, 
    # because sub-widgets (AccountManagerTab) schedule tasks in their __init__
    loop = qasync.QEventLoop(app)
    asyncio.set_event_loop(loop)
    
    main_window = MainWindow()
    main_window.show()
    
    with loop:
        loop.run_forever()

if __name__ == "__main__":
    launch_gui()
