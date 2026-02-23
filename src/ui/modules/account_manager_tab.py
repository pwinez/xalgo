from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QTableWidget, QTableWidgetItem, QHeaderView, 
    QGroupBox, QLineEdit, QComboBox, QAbstractItemView, QFormLayout, QMessageBox, QDialog
)
from PyQt6.QtCore import Qt
from qasync import asyncSlot
import json
from sqlalchemy import select, delete
from src.db.database import AsyncSessionLocal
from src.db.models import BotAccount, PersonaProfile

class AccountSettingsDialog(QDialog):
    """Pop-up to manage or delete an existing BotAccount."""
    def __init__(self, username, current_persona, current_proxy, parent_tab=None, available_personas=None):
        super().__init__(parent_tab)
        self.username = username
        self.parent_tab = parent_tab
        self.available_personas = available_personas or []
        self.username = username
        self.parent_tab = parent_tab
        display_name = username if username.startswith('@') else f"@{username}"
        self.setWindowTitle(f"Hesap Ayarları: {display_name}")
        self.setFixedSize(400, 320)
        self.setModal(True)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        title_lbl = QLabel(f"@{username} Yapılandırması")
        title_lbl.setStyleSheet("font-size: 16px; font-weight: bold; color: #58a6ff;")
        layout.addWidget(title_lbl)

        form_layout = QFormLayout()
        form_layout.setLabelAlignment(Qt.AlignmentFlag.AlignRight)
        
        # Proxy Editable
        self.inp_proxy = QLineEdit(current_proxy)
        self.inp_proxy.setPlaceholderText("IP:PORT:USER:PASS")
        form_layout.addRow("Atanan Proxy:", self.inp_proxy)
        
        # Persona Editable
        self.inp_persona = QComboBox()
        self.inp_persona.setStyleSheet("""
            QComboBox {
                padding: 6px; border-radius: 6px; border: 1px solid #30363d; background-color: #0d1117; color: #c9d1d9;
            }
            QComboBox::drop-down { border: none; }
            QComboBox::down-arrow {
                image: none;
                border-left: 4px solid transparent;
                border-right: 4px solid transparent;
                border-top: 5px solid #8b949e;
                margin-right: 8px;
            }
            QComboBox QAbstractItemView {
                background-color: #161b22; border: 1px solid #30363d; color: #c9d1d9; selection-background-color: #1a2533;
            }
        """)
        
        if self.available_personas:
            self.inp_persona.addItems(self.available_personas)
            if current_persona in self.available_personas:
                self.inp_persona.setCurrentText(current_persona)
            elif current_persona and current_persona != "Bilinmiyor":
                self.inp_persona.addItem(current_persona)
                self.inp_persona.setCurrentText(current_persona)
        else:
            self.inp_persona.addItem(current_persona)
            
        form_layout.addRow("Aktif Persona:", self.inp_persona)
        
        layout.addLayout(form_layout)
        layout.addStretch()

        # Action Buttons
        btn_layout = QHBoxLayout()
        
        self.btn_delete = QPushButton("🗑️ Hesabı Sil")
        self.btn_delete.setObjectName("danger_action")
        self.btn_delete.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_delete.clicked.connect(self.async_delete_account)
        btn_layout.addWidget(self.btn_delete)
        
        btn_layout.addStretch()
        
        self.btn_save = QPushButton("💾 Değişiklikleri Kaydet")
        self.btn_save.setObjectName("primary_action")
        self.btn_save.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_save.clicked.connect(self.async_save_changes)
        btn_layout.addWidget(self.btn_save)
        
        layout.addLayout(btn_layout)

    @asyncSlot()
    async def async_delete_account(self):
        confirm = QMessageBox.question(
            self, "Onay", f"@{self.username} hesabını ağdan ve veritabanından kalıcı olarak silmek istediğinize emin misiniz?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if confirm == QMessageBox.StandardButton.Yes:
            try:
                async with AsyncSessionLocal() as session:
                    stmt = delete(BotAccount).where(BotAccount.username == self.username)
                    await session.execute(stmt)
                    await session.commit()
                QMessageBox.information(self, "Silindi", f"@{self.username} başarıyla silindi.")
                self.accept()
                if self.parent_tab:
                    # Reload the whole table safely
                    import asyncio
                    asyncio.create_task(self.parent_tab.load_initial_data())
            except Exception as e:
                QMessageBox.critical(self, "Hata", f"Silme işlemi başarısız:\n{str(e)}")

    @asyncSlot()
    async def async_save_changes(self):
        new_proxy = self.inp_proxy.text().strip() or "Yerel (Local)"
        new_persona_name = self.inp_persona.currentText()
        try:
            async with AsyncSessionLocal() as session:
                # Resolve new persona ID
                p_stmt = select(PersonaProfile).where(PersonaProfile.name == new_persona_name)
                p_res = await session.execute(p_stmt)
                p_obj = p_res.scalars().first()
                new_persona_id = p_obj.id if p_obj else None

                stmt = select(BotAccount).where(BotAccount.username == self.username)
                result = await session.execute(stmt)
                bot = result.scalars().first()
                if bot:
                    bot.proxy = new_proxy
                    if new_persona_id is not None:
                        bot.persona_id = new_persona_id
                    await session.commit()
            QMessageBox.information(self, "Kaydedildi", f"@{self.username} ayarları güncellendi.")
            self.accept()
            if self.parent_tab:
                import asyncio
                asyncio.create_task(self.parent_tab.load_initial_data())
        except Exception as e:
            QMessageBox.critical(self, "Hata", f"Kayıt işlemi başarısız:\n{str(e)}")


class AccountInjectionForm(QGroupBox):
    """Form to add new bots via Cookie Injection."""
    def __init__(self, table_ref):
        super().__init__("Yeni Bot Ekle (Cookie Enjeksiyonu)")
        self.table_ref = table_ref
        
        layout = QFormLayout(self)
        layout.setLabelAlignment(Qt.AlignmentFlag.AlignRight)
        layout.setContentsMargins(30, 40, 30, 30)
        layout.setHorizontalSpacing(20)
        layout.setVerticalSpacing(20)
        
        self.handle_input = QLineEdit()
        self.handle_input.setPlaceholderText("@kullaniciadi (Örn: @xalgotr)")
        
        self.cookie_input = QLineEdit()
        self.cookie_input.setPlaceholderText("JSON Cookie metnini buraya yapıştırın...")
        self.cookie_input.setEchoMode(QLineEdit.EchoMode.Password)
        
        self.persona_combo = QComboBox()
        # Dinamik olarak veritabanından dolacak
        
        self.proxy_input = QLineEdit()
        self.proxy_input.setPlaceholderText("IP:PORT:USER:PASS (Bırakılırsa local IP)")
        
        self.btn_add = QPushButton("Ağa Dahil Et")
        self.btn_add.setObjectName("primary_action")
        self.btn_add.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_add.clicked.connect(self.async_add_bot)
        self.btn_add.setMinimumWidth(150)
        
        # We will populate the combo box dynamically from DB during table init, 
        # but let's keep some fallbacks just in case
        
        layout.addRow("X Kullanıcı Adı:", self.handle_input)
        layout.addRow("Bağlantı Çerezi:", self.cookie_input)
        layout.addRow("Yapay Zeka Personası:", self.persona_combo)
        layout.addRow("Proxy Ağı:", self.proxy_input)
        
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        btn_layout.addWidget(self.btn_add)
        layout.addRow("", btn_layout)

    @asyncSlot()
    async def async_add_bot(self):
        handle = self.handle_input.text().strip()
        persona_name = self.persona_combo.currentText()
        proxy = self.proxy_input.text().strip() or "Yerel (Local)"
        cookie_text = self.cookie_input.text().strip()
        
        if not handle or not cookie_text:
            QMessageBox.warning(self, "Eksik Bilgi", "Lütfen Kullanıcı Adı ve Çerez (Cookie) alanlarını doldurun.")
            return

        try:
            cookie_json = json.loads(cookie_text)
        except json.JSONDecodeError:
            QMessageBox.critical(self, "Hata", "Girdiğiniz çerez geçerli bir JSON değil!")
            return

        self.btn_add.setEnabled(False)
        self.btn_add.setText("Ekleniyor...")

        try:
            async with AsyncSessionLocal() as session:
                # Resolve persona ID if exists
                persona_stmt = select(PersonaProfile).where(PersonaProfile.name == persona_name)
                result = await session.execute(persona_stmt)
                persona_obj = result.scalars().first()
                persona_id = persona_obj.id if persona_obj else None
                
                new_bot = BotAccount(
                    username=handle,
                    target_niche="Bilinmiyor", 
                    session_cookies=cookie_json,
                    proxy=proxy,
                    health_status="Aktif",
                    persona_id=persona_id,
                    is_active=True
                )
                session.add(new_bot)
                await session.commit()
                
            self.table_ref.add_row(handle, persona_name, "Bilinmiyor", proxy, "Aktif")
            QMessageBox.information(self, "Başarılı", f"{handle} ağına başarıyla dahil edildi.")
            self.handle_input.clear()
            self.cookie_input.clear()
            self.proxy_input.clear()
        except Exception as e:
            QMessageBox.critical(self, "Veritabanı Hatası", f"Kayıt eklenemedi:\n{str(e)}")
        finally:
            self.btn_add.setEnabled(True)
            self.btn_add.setText("Ağa Dahil Et")


class AccountsTable(QTableWidget):
    """Detailed grid displaying active bots."""
    def __init__(self):
        super().__init__(0, 6)
        self.setHorizontalHeaderLabels([
            "Kullanıcı Adı", "Persona (Yapay Zeka)", "Hedef Niş", 
            "Atanan Proxy", "Hesap Sağlığı", "Eylemler"
        ])
        
        header = self.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.ResizeToContents)
        
        self.verticalHeader().setVisible(False)
        self.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)

    def add_row(self, handle, persona, niche, proxy, health):
        row = self.rowCount()
        self.insertRow(row)
        
        # INCREASE ROW HEIGHT SLIGHTLY SO THE BUTTON CAN BREATHE
        self.setRowHeight(row, 60)
        
        # Center align most textual columns
        def make_item(text):
            item = QTableWidgetItem(text)
            item.setTextAlignment(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft)
            return item

        self.setItem(row, 0, make_item(handle))
        self.setItem(row, 1, make_item(persona))
        self.setItem(row, 2, make_item(niche))
        self.setItem(row, 3, make_item(proxy))
        
        health_item = make_item(health)
        if health == "Aktif":
            health_item.setForeground(Qt.GlobalColor.green)
        elif "Shadowban" in health:
            health_item.setForeground(Qt.GlobalColor.red)
        self.setItem(row, 4, health_item)
        
        # Action Buttons (Stop & Settings)
        btn_stop = QPushButton("Durdur")
        btn_stop.setObjectName("danger_action")
        btn_stop.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_stop.setStyleSheet("font-size: 13px; font-weight: bold; border-radius: 6px; padding: 4px 12px;")
        btn_stop.clicked.connect(lambda _, h=handle: self.handle_stop_bot(h))
        
        btn_settings = QPushButton("⚙️ Ayarlar")
        btn_settings.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_settings.setStyleSheet("""
            QPushButton {
                background-color: transparent; padding: 4px 12px; font-size: 13px; font-weight: bold; border-radius: 6px; color: #8b949e; border: 1px solid #30363d;
            }
            QPushButton:hover { background-color: #30363d; color: #f8fafc; border-color: #8b949e; }
        """)
        # We pass self.parent() assuming parent is AccountManagerTab to handle reloading
        btn_settings.clicked.connect(lambda _, h=handle, per=persona, prx=proxy: self.handle_open_settings(h, per, prx))
        
        btn_wrapper = QWidget()
        btn_layout = QHBoxLayout(btn_wrapper)
        btn_layout.setContentsMargins(8, 8, 8, 8)
        btn_layout.setSpacing(12)
        btn_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        btn_layout.addWidget(btn_stop)
        btn_layout.addWidget(btn_settings)
        
        self.setCellWidget(row, 5, btn_wrapper)

    def handle_stop_bot(self, handle):
        QMessageBox.warning(self, "Modül Devre Dışı", f"{handle} botunu durdurmak için Core Engine entegrasyonu (Faz 9) gereklidir.")
        
    def handle_open_settings(self, handle, persona, proxy):
        # We can fetch the list of personas from the parent tab directly 
        # by searching up the widget tree robustly until we find AccountManagerTab
        parent = self.parentWidget()
        tab_ref = None
        while parent:
            if hasattr(parent, 'injection_form'):
                tab_ref = parent
                break
            parent = parent.parentWidget()
            
        available_personas = []
        if tab_ref and hasattr(tab_ref, 'injection_form'):
            combo_ref = tab_ref.injection_form.persona_combo
            available_personas = [combo_ref.itemText(i) for i in range(combo_ref.count())]

        dialog = AccountSettingsDialog(handle, persona, proxy, parent_tab=tab_ref, available_personas=available_personas)
        dialog.exec()

class AccountManagerTab(QWidget):
    """Module 2: Account & Proxy Manager"""
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)

        title = QLabel("Hesap ve Ağ Yönetimi")
        title.setStyleSheet("font-size: 22px; font-weight: bold; color: #c9d1d9;")
        layout.addWidget(title)
        
        # Upper Split: Injection Form & Global Stats
        upper_layout = QHBoxLayout()
        
        self.table = AccountsTable()
        self.injection_form = AccountInjectionForm(self.table)
        
        # A simple stat box
        stat_box = QGroupBox("Ağ İstatistikleri")
        stat_box.setMinimumWidth(250)
        stat_box.setMaximumWidth(350)
        stat_layout = QVBoxLayout(stat_box)
        stat_layout.setContentsMargins(25, 30, 25, 25)
        stat_layout.setSpacing(15)
        
        self.lbl_total_bots = QLabel("Toplam Aktif Bot: 0")
        self.lbl_total_proxy = QLabel("Sağlam Proxy: 0")
        self.lbl_shadowban = QLabel("Shadowban Riski: Belirsiz")
        
        stat_layout.addWidget(self.lbl_total_bots)
        stat_layout.addWidget(self.lbl_total_proxy)
        stat_layout.addWidget(self.lbl_shadowban)
        stat_layout.addStretch()
        
        upper_layout.addWidget(self.injection_form, stretch=2)
        upper_layout.addWidget(stat_box, stretch=1)
        
        layout.addLayout(upper_layout)
        
        # Lower Split: The Data Table
        list_group = QGroupBox("Entegre Edilmiş Botlar")
        list_layout = QVBoxLayout(list_group)
        list_layout.setContentsMargins(20, 30, 20, 20)
        list_layout.addWidget(self.table)
        
        layout.addWidget(list_group, stretch=1)
        
        # Load Async Data gracefully after the window/loop initializes
        from PyQt6.QtCore import QTimer
        import asyncio
        QTimer.singleShot(0, lambda: asyncio.create_task(self.load_initial_data()))

    async def load_initial_data(self):
        try:
            async with AsyncSessionLocal() as session:
                # Update Personas dropdown
                p_stmt = select(PersonaProfile)
                p_result = await session.execute(p_stmt)
                personas = p_result.scalars().all()
                if personas:
                    self.injection_form.persona_combo.clear()
                    for p in personas:
                        self.injection_form.persona_combo.addItem(p.name)

                # Load Bots
                b_stmt = select(BotAccount)
                b_result = await session.execute(b_stmt)
                bots = b_result.scalars().all()
                
                self.table.setRowCount(0) # clear mock data
                active_bots = 0
                proxy_count = 0
                
                for bot in bots:
                    p_name = "Bilinmiyor"
                    if bot.persona_id:
                        per_stmt = select(PersonaProfile).where(PersonaProfile.id == bot.persona_id)
                        per_res = await session.execute(per_stmt)
                        per_obj = per_res.scalars().first()
                        if per_obj:
                            p_name = per_obj.name
                    
                    self.table.add_row(
                        bot.username,
                        p_name,
                        bot.target_niche or "Belirtilmedi",
                        bot.proxy or "Yerel (Local)",
                        bot.health_status
                    )
                    active_bots += 1
                    if bot.proxy and bot.proxy != "Yerel (Local)":
                        proxy_count += 1
                
                # If combo box is still empty because DB has no personas, fallback 
                if self.injection_form.persona_combo.count() == 0:
                    self.injection_form.persona_combo.addItem("Veritabanı Boş")
                
                # Update global stat labels
                self.lbl_total_bots.setText(f"Toplam Aktif Bot: {active_bots}")
                self.lbl_total_proxy.setText(f"Sağlam Proxy: {proxy_count}/{active_bots}")
                
        except Exception as e:
            print(f"Error loading DB data: {e}")
