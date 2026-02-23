from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QGroupBox, QListWidget, QInputDialog,
    QRadioButton, QFrame, QSlider, QCheckBox, QProgressBar, QDialog, QSizePolicy, QComboBox,
    QScrollArea, QSpinBox, QLineEdit, QMessageBox, QGridLayout
)
from PyQt6.QtCore import Qt

class RangeSliderGroup(QWidget):
    """Custom widget for min-max or singular slider value selection."""
    def __init__(self, label_text, min_val, max_val, default_pos, unit="sn", width=240):
        super().__init__()
        # Use QHBoxLayout with 5, 10, 5, 10 margins to prevent text clipping
        layout = QHBoxLayout(self)
        layout.setContentsMargins(5, 10, 5, 10)
        layout.setSpacing(15)
        
        self.lbl = QLabel(label_text)
        self.lbl.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Preferred)
        self.lbl.setFixedWidth(width)
        self.lbl.setStyleSheet("color: #94a3b8; font-size: 13px;")
        
        self.slider = QSlider(Qt.Orientation.Horizontal)
        self.slider.setMinimum(min_val)
        self.slider.setMaximum(max_val)
        self.slider.setValue(default_pos)
        self.slider.setTickPosition(QSlider.TickPosition.TicksBelow)
        self.slider.setTickInterval(max(1, (max_val - min_val) // 10))
        self.slider.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.slider.setMinimumWidth(100)
        
        self.val_lbl = QLabel(f"{default_pos} {unit}")
        self.val_lbl.setFixedWidth(55)
        self.val_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.val_lbl.setStyleSheet("""
            font-weight: bold; color: #3b82f6; font-size: 11px;
            background-color: rgba(59, 130, 246, 0.05);
            border: 1px solid rgba(59, 130, 246, 0.3);
            border-radius: 4px; padding: 2px 6px;
        """)
        
        self.on_change_callback = None
        self.slider.valueChanged.connect(self._local_change)
        
        layout.addWidget(self.lbl)
        layout.addWidget(self.slider)
        layout.addWidget(self.val_lbl)

    def _local_change(self, v):
        unit = self.val_lbl.text().split()[-1] if ' ' in self.val_lbl.text() else "sn"
        self.val_lbl.setText(f"{v} {unit}")
        if self.on_change_callback and getattr(self, '_initialized', False):
            self.on_change_callback()
            
    def set_initialized(self):
        self._initialized = True


class ToggleSwitchRow(QFrame):
    """Custom switch component replacing standard checkboxes for an elegant list-item look."""
    def __init__(self, title, info_text, default_state=False, parent=None):
        super().__init__(parent)
        self.setObjectName("toggle_switch_row")
        self.setMinimumHeight(44)
        
        # Dynamic QSS for Readability
        self.setStyleSheet("""
            QFrame#toggle_switch_row {
                background-color: transparent;
                border: none;
                border-radius: 8px;
            }
            QFrame#toggle_switch_row:hover {
                background-color: rgba(255, 255, 255, 0.03);
            }
            QLabel#toggle_title {
                color: #f8fafc; font-size: 13px; font-weight: 600;
            }
            QLabel#toggle_info {
                color: #94a3b8; font-size: 10px; font-weight: 500; 
                background-color: rgba(255, 255, 255, 0.03); 
                border-radius: 4px; padding: 2px 6px;
            }
            QFrame#toggle_switch_row:disabled QLabel#toggle_title {
                color: rgba(255, 255, 255, 0.4);
            }
            QFrame#toggle_switch_row:disabled QLabel#toggle_info {
                color: rgba(255, 255, 255, 0.2);
                background-color: transparent;
            }
        """)
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(10)
        
        self.lbl_title = QLabel(title)
        self.lbl_title.setObjectName("toggle_title")
        
        self.lbl_info = QLabel(info_text)
        self.lbl_info.setObjectName("toggle_info")
        
        layout.addWidget(self.lbl_title)
        layout.addSpacing(10) # 10px min spacing
        layout.addWidget(self.lbl_info)
        
        # Proper pushing spacer
        from PyQt6.QtWidgets import QSpacerItem
        layout.addItem(QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum))
        
        # Right side: Switch
        self.chk_master = QCheckBox()
        self.chk_master.setFixedSize(36, 20) 
        self.chk_master.setChecked(default_state)
        self.chk_master.setCursor(Qt.CursorShape.PointingHandCursor)
        self.chk_master.setStyleSheet("""
            QCheckBox::indicator {
                width: 32px; height: 16px; border-radius: 8px;
                border: 1px solid #30363d; background-color: #0d1117;
            }
            QCheckBox::indicator:unchecked {
                background-color: #21262d;
            }
            QCheckBox::indicator:checked {
                background-color: #3b82f6;
                border-color: #3b82f6;
            }
        """)
        
        layout.addWidget(self.chk_master)

    def isChecked(self):
        return self.chk_master.isChecked()
        
    def setEnabled(self, enabled):
        super().setEnabled(enabled)
        self.chk_master.setEnabled(enabled)
        self.lbl_title.setEnabled(enabled)
        self.lbl_info.setEnabled(enabled)

    # Expose the signal directly
    @property
    def toggled(self):
        return self.chk_master.toggled


class SettingsDialog(QDialog):
    """Pop-up dialog to hold the sliders for a specific action step."""
    def __init__(self, step_title, has_probability=True, has_typing_speed=False, has_ai_settings=False, default_prob=50, default_typing=20, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"Ayarlar: {step_title}")
        
        # Calculate dynamic height
        base_h = 150
        if has_typing_speed: base_h += 50
        if has_ai_settings: base_h += 130 # Space for 2 combo boxes
        self.setFixedSize(460, base_h)
        self.setModal(True)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        title_lbl = QLabel(step_title)
        title_lbl.setStyleSheet("font-size: 16px; font-weight: bold; color: #3b82f6;")
        layout.addWidget(title_lbl)
        
        if has_probability:
            self.prob_slider = RangeSliderGroup("🎲 Gerçekleşme İhtimali:", 0, 100, default_prob, unit="%")
            layout.addWidget(self.prob_slider)
        else:
            self.prob_slider = None
            
        # Optional AI Settings Blocks (Tone & Length)
        if has_ai_settings:
            ai_lbl = QLabel("🧠 Yapay Zeka (Gemini) Yanıt Ayarları:")
            ai_lbl.setStyleSheet("color: #a5b4fc; font-weight: bold; font-size: 13px; margin-top: 5px;")
            layout.addWidget(ai_lbl)
            
            tone_layout = QHBoxLayout()
            tone_lbl = QLabel("🎭 Stil / Persona:")
            tone_lbl.setFixedWidth(130)
            tone_lbl.setStyleSheet("color: #94a3b8; font-size: 13px;")
            self.combo_tone = QComboBox()
            self.combo_tone.addItems([
                "Doğal & Samimi (Önerilen)",
                "Soru Soran (Yüksek Etkileşim / Reply Tetikler)",
                "Zıtlaşan / Tartışmacı (Viral Potansiyel)",
                "Profesyonel / Sektörel",
                "Esprili / Mizahi"
            ])
            self.combo_tone.setCurrentIndex(1) # Default to Questioning for high engagement
            tone_layout.addWidget(tone_lbl)
            tone_layout.addWidget(self.combo_tone)
            layout.addLayout(tone_layout)
            
            len_layout = QHBoxLayout()
            len_lbl = QLabel("📏 Yanıt Uzunluğu:")
            len_lbl.setFixedWidth(130)
            len_lbl.setStyleSheet("color: #94a3b8; font-size: 13px;")
            self.combo_len = QComboBox()
            self.combo_len.addItems([
                "Kısa (1-2 Cümle - Temiz & Hızlı)",
                "Orta (Standart Paragraf)",
                "Uzun (Detaylı Analiz - Thread Başlatıcı)"
            ])
            self.combo_len.setCurrentIndex(0) # Default to short
            len_layout.addWidget(len_lbl)
            len_layout.addWidget(self.combo_len)
            layout.addLayout(len_layout)
            
            import asyncio
            from PyQt6.QtCore import QTimer
            QTimer.singleShot(0, lambda: asyncio.create_task(self.load_personas()))

        if has_typing_speed:
            self.typing_slider = RangeSliderGroup("🗣️ Yorum Yazma Süresi (Typing Sim):", 5, 45, default_typing)
            layout.addWidget(self.typing_slider)
        else:
            self.typing_slider = None
            
        layout.addStretch()
        
        close_btn = QPushButton("Kaydet ve Kapat")
        close_btn.setObjectName("primary_action")
        close_btn.clicked.connect(self.accept)
        layout.addWidget(close_btn)

    def init_sliders(self, callback):
        if self.prob_slider:
            self.prob_slider.on_change_callback = callback
            self.prob_slider.set_initialized()
        if hasattr(self, 'typing_slider') and self.typing_slider:
            self.typing_slider.on_change_callback = callback
            self.typing_slider.set_initialized()

    async def load_personas(self):
        try:
            from src.db.database import AsyncSessionLocal
            from src.db.models import PersonaProfile
            from sqlalchemy import select
            async with AsyncSessionLocal() as session:
                result = await session.execute(select(PersonaProfile))
                personas = result.scalars().all()
            
            if personas:
                self.combo_tone.insertSeparator(self.combo_tone.count())
                for p in personas:
                    self.combo_tone.addItem(p.name, p.id)
        except Exception as e:
            print(f"Error loading personas for SettingsDialog: {e}")


class ActionSequenceStepCompact(QFrame):
    """A compact row for an action step with a Settings gear button. Connected to Section A check."""
    def __init__(self, step_title, master_checkbox, is_mandatory=False, has_typing_speed=False, has_ai_settings=False, default_prob=50, default_typing=20, parent_tab=None):
        super().__init__()
        self.parent_tab = parent_tab
        self.master_checkbox = master_checkbox
        self.setObjectName("action_step_compact")
        
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setMinimumHeight(58)
        
        self.setStyleSheet("""
            QFrame#action_step_compact {
                background-color: rgba(255, 255, 255, 0.02);
                border: 1px solid rgba(55, 65, 81, 0.4);
                border-left: 3px solid #3b82f6;
                border-radius: 8px;
                padding: 12px 14px;
                margin-top: 4px;
                margin-bottom: 4px;
            }
            QFrame#action_step_compact:hover {
                background-color: rgba(255, 255, 255, 0.05);
                border-color: #3b82f6;
            }
        """)

        
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setAlignment(Qt.AlignmentFlag.AlignVCenter)
        
        self.lbl_title = QLabel(step_title)
        self.lbl_title.setWordWrap(False) # Keep single line
        self.lbl_title.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        
        # Unified typography for Section C
        if is_mandatory:
            self.lbl_title.setStyleSheet("font-size: 13px; font-weight: bold; color: #f1f5f9;")
        else:
            self.lbl_title.setStyleSheet("font-size: 12px; font-weight: 500; color: #94a3b8;")

            self.master_checkbox.toggled.connect(self.setVisible)
            self.setVisible(self.master_checkbox.isChecked())
            
        main_layout.addWidget(self.lbl_title)
        main_layout.addStretch()
        
        if not is_mandatory:
            self.settings_dialog = SettingsDialog(
                step_title, 
                has_probability=True, 
                has_typing_speed=has_typing_speed,
                has_ai_settings=has_ai_settings,
                default_prob=default_prob,
                default_typing=default_typing,
                parent=self.parent_tab
            )
            
            self.btn_settings = QPushButton("⋮")
            self.btn_settings.setFixedSize(24, 24)
            self.btn_settings.setStyleSheet("""
                QPushButton { background-color: transparent; font-size: 14px; color: #8b949e; border: none; }
                QPushButton:hover { background-color: #30363d; color: #f8fafc; border-radius: 12px; }
            """)
            self.btn_settings.setCursor(Qt.CursorShape.PointingHandCursor)
            self.btn_settings.clicked.connect(self.settings_dialog.exec)
            main_layout.addWidget(self.btn_settings)


class AccountRowWidget(QFrame):
    def __init__(self, acc_name, is_checked=False, default_limits=(30, 15, 5)):
        super().__init__()
        self.setStyleSheet("""
            QFrame { background-color: #0d1117; border-bottom: 1px solid #1e222a; margin: 0px; padding: 0px; }
            QCheckBox { color: #e2e8f0; font-size: 14px; font-weight: bold; }
            QCheckBox::indicator { width: 20px; height: 20px; border-radius: 4px; border: 1px solid #484f58; }
            QCheckBox::indicator:checked { background-color: #3b82f6; border: 1px solid #3b82f6; }
        """)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 12, 15, 12)
        
        self.chk = QCheckBox(acc_name)
        self.chk.setChecked(is_checked)
        layout.addWidget(self.chk)
        
        self.settings_panel = QWidget()
        set_layout = QHBoxLayout(self.settings_panel)
        set_layout.setContentsMargins(28, 5, 0, 0)
        set_layout.setSpacing(10)
        
        def make_spinbox(label, default_val):
            lbl = QLabel(label)
            lbl.setStyleSheet("color: #94a3b8; font-size: 12px; border: none;")
            spn = QSpinBox()
            spn.setRange(0, 999)
            spn.setValue(default_val)
            spn.setFixedWidth(55)
            spn.setStyleSheet("""
                QSpinBox { background-color: #0d1117; color: #f8fafc; border: 1px solid #30363d; border-radius: 4px; padding: 4px; }
                QSpinBox::up-button, QSpinBox::down-button { width: 0px; }
            """)
            set_layout.addWidget(lbl)
            set_layout.addWidget(spn)
            return spn
            
        self.spn_like = make_spinbox("👍 Maks Beğeni:", default_limits[0])
        self.spn_reply = make_spinbox("💬 Yorum:", default_limits[1])
        self.spn_repost = make_spinbox("🔁 RT:", default_limits[2])
        set_layout.addStretch()
        
        layout.addWidget(self.settings_panel)
        
        self.settings_panel.setVisible(is_checked)
        self.chk.toggled.connect(self.settings_panel.setVisible)

class AccountSelectionDialog(QDialog):
    """Pop-up dialog for selecting bots and their per-account quotas."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Çalışacak Hesapları Seç")
        self.setFixedSize(560, 520)
        self.setModal(True)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(15)
        
        # Header
        title_lbl = QLabel("Hesap, Çalışma Modu ve İşlem Kotaları")
        title_lbl.setStyleSheet("font-size: 18px; font-weight: bold; color: #3b82f6;")
        layout.addWidget(title_lbl)
        
        # Execution Mode Option
        mode_layout = QHBoxLayout()
        mode_lbl = QLabel("Çalışma Modu:")
        mode_lbl.setStyleSheet("color: #94a3b8; font-weight: bold; font-size: 14px;")
        
        self.combo_mode = QComboBox()
        self.combo_mode.addItems([
            "Eşzamanlı (Tüm botlar anında başlar - Agresif)",
            "Sırayla (Biri bitince diğeri başlar - Organik)"
        ])
        self.combo_mode.setStyleSheet("""
            QComboBox { 
                background-color: #0d1117; color: #e2e8f0; border: 1px solid #30363d; 
                border-radius: 6px; padding: 8px; font-size: 13px; min-width: 250px;
            }
            QComboBox::drop-down { border: none; }
        """)
        mode_layout.addWidget(mode_lbl)
        mode_layout.addWidget(self.combo_mode)
        mode_layout.addStretch()
        layout.addLayout(mode_layout)

        # Account List Instruction
        info_lbl = QLabel("Aktif etmek istediğiniz hesapları işaretleyin ve hedef işlem kotalarını belirleyin:")
        info_lbl.setWordWrap(True)
        info_lbl.setStyleSheet("color: #94a3b8; font-size: 13px; margin-top: 10px;")
        layout.addWidget(info_lbl)
        
        # Scroll Area for Accounts
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setStyleSheet("""
            QScrollArea { border: 1px solid #30363d; border-radius: 8px; background-color: #0d1117; }
            QScrollBar:vertical { background: #0d1117; width: 8px; margin: 0px; }
            QScrollBar::handle:vertical { background: #30363d; border-radius: 4px; min-height: 20px; }
        """)
        
        self.scroll_content = QWidget()
        self.scroll_content.setStyleSheet("background-color: #0d1117;")
        self.scroll_layout = QVBoxLayout(self.scroll_content)
        self.scroll_layout.setContentsMargins(0, 0, 0, 0)
        self.scroll_layout.setSpacing(0)
        
        self.accounts = []
        self.row_widgets = []
            
        self.scroll_layout.addStretch()
        self.scroll_area.setWidget(self.scroll_content)
        layout.addWidget(self.scroll_area)
        
        # Load initially
        from PyQt6.QtCore import QTimer
        import asyncio
        QTimer.singleShot(0, lambda: asyncio.create_task(self.load_accounts()))
        
        # Save Button
        self.btn_save = QPushButton("Seçimleri ve Kotaları Kaydet")
        self.btn_save.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_save.setStyleSheet("""
            QPushButton {
                background-color: #10b981;
                color: #ffffff;
                border-radius: 6px;
                padding: 12px;
                font-size: 14px;
                font-weight: bold;
                border: none;
            }
            QPushButton:hover {
                background-color: #059669;
            }
        """)
        self.btn_save.clicked.connect(self.accept)
        layout.addWidget(self.btn_save)

    def get_selected_count(self):
        return sum(1 for row in self.row_widgets if row.chk.isChecked())

    def get_selected_bots(self):
        """Returns a list of dicts with bot_id and action quotas for checked bots."""
        selected = []
        for row in self.row_widgets:
            if row.chk.isChecked():
                selected.append({
                    "bot_id": getattr(row, 'bot_id', None),
                    "username": row.chk.text().split()[0].replace('@', ''),
                    "max_likes": row.spn_like.value(),
                    "max_replies": row.spn_reply.value(),
                    "max_reposts": row.spn_repost.value()
                })
        return selected

    async def load_accounts(self):
        try:
            from src.db.database import AsyncSessionLocal
            from src.db.models import BotAccount, PersonaProfile
            from sqlalchemy import select
            
            async with AsyncSessionLocal() as session:
                b_stmt = select(BotAccount).where(BotAccount.is_active == True)
                b_result = await session.execute(b_stmt)
                bots = b_result.scalars().all()
                
                # Clear all widgets
                while self.scroll_layout.count():
                    item = self.scroll_layout.takeAt(0)
                    if item.widget():
                        item.widget().deleteLater()
                
                self.row_widgets.clear()
                
                for i, bot in enumerate(bots):
                    p_name = "Bilinmiyor"
                    if bot.persona_id:
                        per_res = await session.execute(select(PersonaProfile).where(PersonaProfile.id == bot.persona_id))
                        p_obj = per_res.scalars().first()
                        if p_obj: 
                            p_name = p_obj.name
                            
                    acc_label = f"@{bot.username} ({p_name})"
                    row = AccountRowWidget(acc_label, is_checked=(i<2), default_limits=(30, 20, 5))
                    row.bot_id = bot.id # Inject ID for reference
                    self.scroll_layout.addWidget(row)
                    self.row_widgets.append(row)
                
                self.scroll_layout.addStretch()
                if self.parent():
                    self.parent().update_account_btn_text()
        except Exception as e:
            print("Error loading bots for dialog:", e)


class AutoEngagementTab(QWidget):
    """Module 4: Auto-Engagement & Workflow Builder"""
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(5)

        # TITLE & SAFETY SCORE ROW
        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(0, 0, 0, 2)
        title = QLabel("⚙️ Otonom Bot Motoru")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #f1f5f9;")
        header_layout.addWidget(title)
        header_layout.addStretch()
        
        score_layout = QVBoxLayout()
        score_layout.setSpacing(5)
        
        score_header_layout = QHBoxLayout()
        score_title = QLabel("Güvenlik Skoru:")
        score_title.setStyleSheet("color: #94a3b8; font-size: 13px;")
        
        self.score_lbl = QLabel("Mükemmel")
        self.score_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.score_lbl.setProperty("class", "status-badge-green")
        
        score_header_layout.addWidget(score_title)
        score_header_layout.addWidget(self.score_lbl)
        score_header_layout.addStretch()
        
        score_layout.addLayout(score_header_layout)
        
        self.score_bar = QProgressBar()
        self.score_bar.setRange(0, 100)
        self.score_bar.setValue(90)
        self.score_bar.setTextVisible(False)
        self.score_bar.setFixedHeight(8)
        self.score_bar.setStyleSheet("""
            QProgressBar { border: none; background-color: #1e2230; border-radius: 4px; height: 8px; }
            QProgressBar::chunk { background-color: #10b981; border-radius: 4px; }
        """)
        score_layout.addWidget(self.score_bar)
        header_layout.addLayout(score_layout)
        
        layout.addLayout(header_layout)

        # ELITE COMPACT MAIN CONTENT (NO SCROLL)
        main_content_container = QWidget()
        content_layout = QHBoxLayout(main_content_container)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(10)
        
        # COLUMN WIDGETS
        left_col_widget = QWidget()
        left_col = QVBoxLayout(left_col_widget)
        left_col.setContentsMargins(0, 0, 0, 0)
        left_col.setSpacing(5)
        
        right_col_widget = QWidget()
        right_col = QVBoxLayout(right_col_widget)
        right_col.setContentsMargins(0, 0, 0, 0)
        right_col.setSpacing(2)
        
        # 0. Hesap Seçimi
        acc_group = QGroupBox("Hesap Seçimi")
        acc_layout = QVBoxLayout(acc_group)
        acc_layout.setContentsMargins(15, 20, 15, 15)
        
        self.account_dialog = AccountSelectionDialog(self)
        self.account_dialog.accepted.connect(self.update_account_btn_text)
        
        self.btn_select_accounts = QPushButton(f"👥 Seçili Hesaplar: {self.account_dialog.get_selected_count()} Aktif")
        self.btn_select_accounts.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_select_accounts.setFixedHeight(46)
        self.btn_select_accounts.setStyleSheet("""
            QPushButton {
                background-color: rgba(59, 130, 246, 0.08); 
                padding: 4px 14px; 
                font-size: 14px; 
                border-radius: 8px; 
                color: #e2e8f0; 
                font-weight: 600; 
                border: 1px solid rgba(59, 130, 246, 0.2);
                text-align: center;
            }
            QPushButton:hover { 
                background-color: rgba(59, 130, 246, 0.15); 
                border-color: #3b82f6;
                color: #ffffff;
            }
        """)
        self.btn_select_accounts.clicked.connect(self.open_account_dialog)
        
        acc_layout.addWidget(self.btn_select_accounts)
        left_col.addWidget(acc_group)
        
        target_group = QGroupBox("A. Gezinme Modu ve Aktivatörler")
        target_layout = QVBoxLayout(target_group)
        target_layout.setContentsMargins(15, 25, 15, 15)
        target_layout.setSpacing(8)
        
        radio_layout = QHBoxLayout()
        radio_layout.setContentsMargins(5, 5, 5, 10)
        radio_layout.setSpacing(30)
        radio_layout.setAlignment(Qt.AlignmentFlag.AlignVCenter)
        
        self.radio_timeline = QRadioButton("🏠  Organik Anasayfa")
        self.radio_timeline.setChecked(True)
        self.radio_timeline.setCursor(Qt.CursorShape.PointingHandCursor)
        self.radio_timeline.setStyleSheet("font-weight: 600; color: #f1f5f9; background-color: transparent;")
        
        self.radio_search = QRadioButton("🔍  Hedefli Niş")
        self.radio_search.setCursor(Qt.CursorShape.PointingHandCursor)
        self.radio_search.setStyleSheet("font-weight: 600; color: #f1f5f9; background-color: transparent;")
        
        radio_layout.addWidget(self.radio_timeline)
        radio_layout.addWidget(self.radio_search)
        radio_layout.addStretch()
        target_layout.addLayout(radio_layout)
        
        self.keyword_panel = QWidget()
        kw_layout = QVBoxLayout(self.keyword_panel)
        kw_layout.setContentsMargins(30, 0, 0, 0)
        self.keyword_list = QListWidget()
        self.keyword_list.setMaximumHeight(60) 
        kw_layout.addWidget(self.keyword_list)
        btn_add_kw = QPushButton("+ Yeni Kelime Ekle")
        btn_add_kw.clicked.connect(self.add_keyword)
        kw_layout.addWidget(btn_add_kw)
        target_layout.addWidget(self.keyword_panel)
        self.keyword_panel.setVisible(False)
        self.radio_search.toggled.connect(self.keyword_panel.setVisible)
        
        target_layout.addSpacing(10)
        
        lbl_act = QLabel("Otonom Bot İzinleri (Optimized by X-Algo):")
        lbl_act.setStyleSheet("color: #64748b; font-size: 13px; font-weight: bold;")
        lbl_act.setWordWrap(True)
        target_layout.addWidget(lbl_act)
        
        self.chk_master_like = ToggleSwitchRow("👍 Oto-Beğeni İzni", "(Çarpan: 0.5x)", True)
        self.chk_master_reply = ToggleSwitchRow("🤖 Akıllı Yanıt İzni", "(Çarpan: 27x)", False)
        self.chk_master_repost = ToggleSwitchRow("🔁 Oto-Repost İzni", "(Çarpan: 1x)", False)
        self.chk_master_follow = ToggleSwitchRow("👥 Hesap Takibi İzni", "(Anti-Ban Yüksek)", False)
        
        for chk in [self.chk_master_like, self.chk_master_reply, self.chk_master_repost, self.chk_master_follow]:
            target_layout.addWidget(chk)
            chk.toggled.connect(self.calculate_safety_score)
            
        left_col.addWidget(target_group)

        # Global X-Algorithm Simulators
        sim_group = QGroupBox("B. X-Algoritması Global Simülasyonları")
        sim_layout = QVBoxLayout(sim_group)
        sim_layout.setContentsMargins(15, 25, 15, 15)
        sim_layout.setSpacing(8)
        
        self.info_sim = QLabel(" ⚠️ Shadowban Engelleyici: 'Dwell Time' X-Algoritmasını %90 simüle eder.")
        self.info_sim.setWordWrap(True)
        self.info_sim.setMinimumHeight(28)
        self.info_sim.setStyleSheet("""
            color: #fbbf24; 
            background-color: rgba(251, 191, 36, 0.1); 
            border: 1px solid rgba(251, 191, 36, 0.3);
            border-radius: 6px; 
            padding: 6px 10px;
            font-size: 11px; 
            font-weight: 600;
        """)
        sim_layout.addWidget(self.info_sim)
        
        # Proper spacing layout to fit vertically without clipping
        sliders_layout = QVBoxLayout()
        sliders_layout.setSpacing(5)
        
        self.dwell_slider = RangeSliderGroup("👀 Dwell Time (Okuma Süresi):", 15, 60, 25, width=220)
        self.scroll_slider = RangeSliderGroup("📜 Scroll Hızı (Kaydırma):", 1, 15, 5, width=220)
        self.action_delay_slider = RangeSliderGroup("⏱️ Eylemler Arası Ort. Bekleme:", 3, 20, 8, width=220)

        sliders_layout.addWidget(self.dwell_slider)
        sliders_layout.addWidget(self.scroll_slider)
        sliders_layout.addWidget(self.action_delay_slider)
        sim_layout.addLayout(sliders_layout)
        
        left_col.addWidget(sim_group)
        left_col.addStretch()


        # ==========================================
        # RIGHT COLUMN (Workflow)
        # ==========================================
        # right_col defined above
        
        algo_group = QGroupBox("C. Akış Zinciri (Sadece Aktif Eylemler)")
        algo_layout = QVBoxLayout(algo_group)
        algo_layout.setContentsMargins(15, 25, 15, 15)
        algo_layout.setSpacing(10)
        
        info_seq = QLabel("Bot sırasıyla aşağı uygulayacaktır. (Zamanlamalar soldaki Global tablodan alınır)")
        info_seq.setWordWrap(True)
        info_seq.setStyleSheet("color: #94a3b8; font-size: 12px; margin-bottom: 20px;")
        algo_layout.addWidget(info_seq)

        self.step_dwell = ActionSequenceStepCompact(
            "1. ⬇️ Gönderiyi İncele & Kaydır (Süre: B'den alınır)", 
            master_checkbox=None, 
            is_mandatory=True, 
            parent_tab=self
        )
        
        self.step_like = ActionSequenceStepCompact(
            "2. ⬇️ Beğeni Bırak (Like)", 
            self.chk_master_like, 
            default_prob=70, 
            parent_tab=self
        )

        # AI Reply Step receives has_ai_settings=True to show the comboboxes
        self.step_reply = ActionSequenceStepCompact(
            "3. ⬇️ Akıllı Yanıt (Gemini AI Yorumu)", 
            self.chk_master_reply, 
            has_typing_speed=True, 
            has_ai_settings=True, # Critical
            default_prob=45, 
            default_typing=25, 
            parent_tab=self
        )

        self.step_repost = ActionSequenceStepCompact(
            "4. ⬇️ Yeniden Paylaş (Repost)", 
            self.chk_master_repost, 
            default_prob=15, 
            parent_tab=self
        )
        
        self.step_follow = ActionSequenceStepCompact(
            "5. ⬇️ Hesabı Takip Et (Follow)", 
            self.chk_master_follow, 
            default_prob=5, 
            parent_tab=self
        )

        algo_layout.addWidget(self.step_dwell)
        algo_layout.addWidget(self.step_like)
        algo_layout.addWidget(self.step_reply)
        algo_layout.addWidget(self.step_repost)
        algo_layout.addWidget(self.step_follow)
        algo_layout.addStretch()
        
        # Initialize callbacks
        self.dwell_slider.on_change_callback = self.calculate_safety_score
        self.dwell_slider.set_initialized()
        self.action_delay_slider.on_change_callback = self.calculate_safety_score
        self.action_delay_slider.set_initialized()

        for step in [self.step_like, self.step_reply, self.step_repost, self.step_follow]:
            step.settings_dialog.init_sliders(self.calculate_safety_score)
            
        right_col.addWidget(algo_group)
        right_col.addStretch()

        # Assemble layout
        content_layout.addWidget(left_col_widget, stretch=5)
        content_layout.addWidget(right_col_widget, stretch=4)
        layout.addWidget(main_content_container, stretch=1)
        
        # ==========================================
        # FOOTER ACTION BAR
        # ==========================================
        footer_group = QFrame()
        footer_group.setStyleSheet("""
            QFrame {
                background-color: #161b22;
                border: 1px solid #30363d;
                border-radius: 12px;
                padding: 16px;
            }
        """)
        footer_layout = QHBoxLayout(footer_group)
        footer_layout.setContentsMargins(20, 15, 20, 15)
        footer_layout.setSpacing(20)
        footer_layout.setAlignment(Qt.AlignmentFlag.AlignVCenter)
        
        # Left side: URL Input
        lbl_url = QLabel("🎯 Hedef Tweet URL:")
        lbl_url.setStyleSheet("color: #94a3b8; font-size: 11px; font-weight: bold; border: none; background: transparent;")
        
        self.target_url_input = QLineEdit()
        self.target_url_input.setPlaceholderText("https://x.com/...")
        self.target_url_input.setMaximumWidth(280)
        self.target_url_input.setFixedHeight(34)
        self.target_url_input.setStyleSheet("QLineEdit { background-color: #0d1117; color: #f8fafc; border: 1px solid #30363d; border-radius: 6px; padding: 0 10px; font-size: 12px; }")
        
        footer_layout.addWidget(lbl_url)
        footer_layout.addWidget(self.target_url_input)
        
        # Middle: Urgent Boost Checkbox
        self.urgent_boost_checkbox = QCheckBox("🚀 Hızlı Takviye")
        self.urgent_boost_checkbox.setStyleSheet("""
            QCheckBox {
                color: #fbbf24; 
                font-weight: 600; 
                font-size: 13px; 
                border: none; 
                background: transparent; 
                spacing: 8px; /* Prevents text overlap with check box */
            }
        """)
        footer_layout.addWidget(self.urgent_boost_checkbox)
        
        footer_layout.addStretch()
        
        # Right Side: MAIN START BUTTON
        self.btn_start = QPushButton("🟢 İşlem Zincirini Başlat (Otonom)")
        self.btn_start.setObjectName("primary_action")
        self.btn_start.setMinimumWidth(240) 
        self.btn_start.setFixedHeight(38)
        self.btn_start.setStyleSheet("""
            QPushButton {
                background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #10b981, stop:1 #059669);
                color: white;
                font-size: 14px; 
                font-weight: bold; 
                border-radius: 6px;
                border: none;
            }
            QPushButton:hover {
                background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #34d399, stop:1 #10b981);
            }
        """)
        self.is_running = False
        self.btn_start.clicked.connect(self.toggle_network)
        footer_layout.addWidget(self.btn_start)
        
        layout.addWidget(footer_group)
        self.calculate_safety_score()

    def open_account_dialog(self):
        import asyncio
        asyncio.create_task(self.account_dialog.load_accounts())
        self.account_dialog.exec()

    def add_keyword(self):
        text, ok = QInputDialog.getText(self, "Yeni Kelime", "Aranacak Anahtar Kelime veya Niş:")
        if ok and text:
            self.keyword_list.addItem(text.strip())

    def calculate_safety_score(self):
        score = 100
        
        dwell = self.dwell_slider.slider.value()
        if dwell < 11: score -= 40
        elif dwell <= 15: score -= 15
            
        inter_delay = self.action_delay_slider.slider.value()
        if inter_delay < 3: score -= 25
        elif inter_delay < 7: score -= 10
            
        if self.chk_master_reply.isChecked():
            prob = self.step_reply.settings_dialog.prob_slider.slider.value()
            if prob > 80: score -= 30
            elif prob > 55: score -= 10
                
        if self.chk_master_like.isChecked() and self.step_like.settings_dialog.prob_slider.slider.value() > 95:
            score -= 15
            
        score = max(0, min(100, score))
        self.score_bar.setValue(score)
        
        if score > 80:
            self.score_lbl.setText("Mükemmel")
            self.score_lbl.setProperty("class", "status-badge-green")
            self.score_bar.setStyleSheet("QProgressBar { background-color: #1e2230; border-radius: 6px; } QProgressBar::chunk { background-color: #10b981; border-radius: 6px; }")
        elif score > 50:
            self.score_lbl.setText("Dikkat")
            self.score_lbl.setProperty("class", "status-badge-yellow")
            self.score_bar.setStyleSheet("QProgressBar { background-color: #1e2230; border-radius: 6px; } QProgressBar::chunk { background-color: #f59e0b; border-radius: 6px; }")
        else:
            self.score_lbl.setText("RİSKLİ")
            self.score_lbl.setProperty("class", "status-badge-red")
            self.score_bar.setStyleSheet("QProgressBar { background-color: #1e2230; border-radius: 6px; } QProgressBar::chunk { background-color: #ef4444; border-radius: 6px; }")
            
        self.score_lbl.style().unpolish(self.score_lbl)
        self.score_lbl.style().polish(self.score_lbl)

    def update_account_btn_text(self):
        count = self.account_dialog.get_selected_count()
        self.btn_select_accounts.setText(f"👥 Hesap Seç: {count} Aktif")

    def toggle_network(self):
        self.is_running = not self.is_running
        if self.is_running:
            self.start_engagement_workflow()
            self.btn_start.setText("🛑 Zinciri Durdur")
            self.btn_start.setObjectName("danger_action")
            self.btn_start.style().unpolish(self.btn_start)
            self.btn_start.style().polish(self.btn_start)
            
            self.radio_timeline.setEnabled(False)
            self.radio_search.setEnabled(False)
            self.chk_master_like.setEnabled(False)
            self.chk_master_reply.setEnabled(False)
            self.chk_master_repost.setEnabled(False)
            self.chk_master_follow.setEnabled(False)
            self.step_like.btn_settings.setEnabled(False)
            self.step_reply.btn_settings.setEnabled(False)
            self.step_repost.btn_settings.setEnabled(False)
            self.step_follow.btn_settings.setEnabled(False)
        else:
            if hasattr(self, 'current_task_id') and self.current_task_id:
                from src.core.celery_app import celery_app
                celery_app.control.revoke(self.current_task_id, terminate=True)
                self.current_task_id = None
                
                # Hard reset the background worker to forcibly stop running browsers/loops
                main_win = self.window()
                if hasattr(main_win, 'service_manager'):
                    import threading
                    def bg_restart():
                        main_win.service_manager.stop_all()
                        import time
                        time.sleep(1)
                        main_win.service_manager.start_celery_worker()
                    threading.Thread(target=bg_restart, daemon=True).start()
                
            self.btn_start.setText("🟢 İşlem Zincirini Başlat (Otonom)")
            self.btn_start.setObjectName("primary_action")
            self.btn_start.style().unpolish(self.btn_start)
            self.btn_start.style().polish(self.btn_start)
            
            self.radio_timeline.setEnabled(True)
            self.radio_search.setEnabled(True)
            self.chk_master_like.setEnabled(True)
            self.chk_master_reply.setEnabled(True)
            self.chk_master_repost.setEnabled(True)
            self.chk_master_follow.setEnabled(True)
            self.step_like.btn_settings.setEnabled(True)
            self.step_reply.btn_settings.setEnabled(True)
            self.step_repost.btn_settings.setEnabled(True)
            self.step_follow.btn_settings.setEnabled(True)

    def start_engagement_workflow(self):
        """
        TASK 2: Gathers UI data, constructs the exact sequential workflow array, and dispatches the Celery task.
        """
        import json

        # 1. Gather Target URL
        target_url = self.target_url_input.text().strip()
        if not target_url and self.radio_search.isChecked():
            # URL might be empty if we are in generic target search mode, but let's assume specific engagement needs a URL
            pass

        # 2. Gather Selected Bot Accounts & Quotas
        selected_bots = self.account_dialog.get_selected_bots()
        if not selected_bots:
            QMessageBox.warning(self, "Hata", "Lütfen en az bir bot hesabı seçin.")
            self.is_running = False
            return

        # 3. Construct the Sequential Action Workflow Array based on UI toggles
        action_sequence = []
        
        # 3a. Dwell Time Simulation (Crucial for the X Algorithm)
        action_sequence.append({
            "action": "read",
            "duration_seconds": self.dwell_slider.slider.value()
        })

        # 3b. Like Interaction (0.5x algorithm multiplier)
        if self.chk_master_like.isChecked():
            action_sequence.append({
                "action": "like",
                "probability": self.step_like.settings_dialog.prob_slider.slider.value() / 100.0
            })
            
        # 3c. Repost Interaction (20x algorithm multiplier)
        if self.chk_master_repost.isChecked():
            action_sequence.append({
                "action": "repost",
                "probability": self.step_repost.settings_dialog.prob_slider.slider.value() / 100.0
            })

        # 3d. Smart Reply Interaction (27x algorithm multiplier - Highest priority)
        if self.chk_master_reply.isChecked():
            action_sequence.append({
                "action": "reply",
                "probability": self.step_reply.settings_dialog.prob_slider.slider.value() / 100.0,
                "typing_speed": self.step_reply.settings_dialog.typing_slider.slider.value(),
                "tone": self.step_reply.settings_dialog.combo_tone.currentText()
            })

        # 4. Package data into a structured payload for Celery
        celery_payload = {
            "target_url": target_url,
            "selected_bots": selected_bots,
            "bot_count": len(selected_bots),
            "execution_mode": self.account_dialog.combo_mode.currentText(),
            "action_sequence": action_sequence,
            "trigger_source": "manual_ui",
            "priority_boost": self.urgent_boost_checkbox.isChecked()
        }

        # 5. Hand-off to Celery Background Worker
        try:
            from src.core.task_routines import execute_engagement_workflow
            
            # Use real Celery delay
            async_result = execute_engagement_workflow.delay(celery_payload)
            self.current_task_id = async_result.id
            task_id = async_result.id
            
            QMessageBox.information(
                self, 
                "Operasyon Başladı", 
                f"Eylem dizisi başarıyla arka plan motoruna (Celery) iletildi.\n\nTask ID: {task_id}\n\nLütfen işlemleri canlı olarak izlemek için 'Genel Bakış' sekmesindeki Terminal ekranını kontrol edin."
            )
        except Exception as e:
            # If Redis/Celery is down
            QMessageBox.critical(self, "Broker Bağlantı Hatası", f"Redis veya Celery Worker başlatılamadı:\n\n{str(e)}")
