import os
import asyncio
from qasync import asyncSlot
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QGroupBox, QLineEdit, QComboBox, 
    QTextEdit, QCheckBox, QFileDialog, QMessageBox, QDateTimeEdit,
    QListWidget, QListWidgetItem
)
from PyQt6.QtCore import Qt, QDateTime
from PyQt6.QtGui import QPixmap

class ImageDropZone(QLabel):
    """Custom Label supporting Drag & Drop for X/Twitter images."""
    def __init__(self):
        super().__init__("📸 Görsel Yükle\n(Sürükle bırak veya tıkla)")
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setObjectName("drop_zone")
        self.setAcceptDrops(True)
        self.setMinimumHeight(180)
        self.image_path = None

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            filepath, _ = QFileDialog.getOpenFileName(
                self, "Görsel Seç", "", "Resim Dosyaları (*.png *.jpg *.jpeg)"
            )
            if filepath:
                self.load_image(filepath)

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.accept()
        else:
            event.ignore()

    def dropEvent(self, event):
        for url in event.mimeData().urls():
            filepath = url.toLocalFile()
            if filepath.lower().endswith(('.png', '.jpg', '.jpeg')):
                self.load_image(filepath)
                break

    def load_image(self, filepath):
        self.image_path = filepath
        pixmap = QPixmap(filepath)
        # Scale to preserve aspect ratio within the label
        scaled_pixmap = pixmap.scaled(self.size(), Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
        self.setPixmap(scaled_pixmap)


class AISchedulerTab(QWidget):
    """Module 3: AI Post Scheduler & Generator"""
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(25)

        title = QLabel("📝 Yapay Zeka İçerik Üretimi ve Planlayıcı")
        title.setStyleSheet("font-size: 26px; font-weight: bold; color: #f1f5f9; margin-bottom: 15px;")
        layout.addWidget(title)

        # Content Split Layout
        content_layout = QHBoxLayout()
        content_layout.setSpacing(25)

        # Left Column: Inputs
        input_group = QGroupBox("İçerik Girdileri")
        input_layout = QVBoxLayout(input_group)
        input_layout.setContentsMargins(30, 40, 30, 30)
        input_layout.setSpacing(20)
        
        self.image_drop = ImageDropZone()
        input_layout.addWidget(self.image_drop)

        input_layout.addWidget(QLabel("Kısa Komut / Ana Fikir:"))
        self.prompt_input = QLineEdit()
        self.prompt_input.setPlaceholderText("Örn: Hafta sonu geceye hazırlık, crypto eleştirisi vb...")
        input_layout.addWidget(self.prompt_input)

        input_layout.addSpacing(10)
        input_layout.addWidget(QLabel("İçeriği Üretecek/Paylaşacak Hesap:"))
        self.persona_combo = QComboBox()
        # Populated dynamically via DB later
        input_layout.addWidget(self.persona_combo)

        input_layout.addSpacing(25)
        self.btn_generate = QPushButton("✨ Gemini AI ile Oluştur")
        self.btn_generate.setObjectName("primary_action")
        self.btn_generate.setMinimumHeight(45)
        self.btn_generate.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_generate.clicked.connect(self.generate_content)
        input_layout.addWidget(self.btn_generate)
        input_layout.addStretch()

        content_layout.addWidget(input_group, stretch=1)

        # Right Column: Output & Scheduling
        output_group = QGroupBox("AI Önizleme & Zamanlayıcı")
        output_layout = QVBoxLayout(output_group)
        output_layout.setContentsMargins(30, 40, 30, 30)
        output_layout.setSpacing(20)
        
        output_layout.addWidget(QLabel("Algoritma Uyumlu İçerik (Manuel Düzenlenebilir):"))
        self.preview_box = QTextEdit()
        self.preview_box.setPlaceholderText("Yapay zeka çıktısı burada belirecek...\nEmojili, uzun ve thread formatına uygun.\n\nİstediğiniz gibi değiştirebilirsiniz.")
        output_layout.addWidget(self.preview_box)

        # Scheduling Sub-group
        output_layout.addSpacing(15)
        schedule_layout = QHBoxLayout()
        schedule_layout.setContentsMargins(0, 10, 0, 10)
        schedule_layout.setSpacing(15)
        schedule_layout.addWidget(QLabel("Paylaşım Zamanı:"))
        self.datetime_picker = QDateTimeEdit(QDateTime.currentDateTime())
        self.datetime_picker.setCalendarPopup(True)
        schedule_layout.addWidget(self.datetime_picker)
        output_layout.addLayout(schedule_layout)

        # CRITICAL AI FEATURE: Boost Checkbox
        output_layout.addSpacing(15)
        self.boost_chk = QCheckBox("🚀 Agresif Boost (Ağa Bağlı Botlarla Anında Etkileşim)")
        self.boost_chk.setToolTip("Seçilirse, alt listedeki botlar bu post paylaşıldıktan sonra gelip insansı delaylarla RT/Like/Reply atarak algoritmayı tetikler.")
        output_layout.addWidget(self.boost_chk)
        
        # Boost Account Target List
        self.boost_list = QListWidget()
        self.boost_list.setMaximumHeight(80)
        self.boost_list.setStyleSheet(
            "QListWidget::item { padding: 5px; } "
            "QListWidget::item:selected { background-color: rgba(59, 130, 246, 0.2); }"
        )
        
        # Populated dynamically via DB later
        output_layout.addWidget(self.boost_list)
        self.boost_list.setVisible(False)
        self.boost_chk.toggled.connect(self.boost_list.setVisible)

        output_layout.addSpacing(25)
        
        action_buttons_layout = QHBoxLayout()
        action_buttons_layout.setSpacing(15)
        
        self.btn_share_now = QPushButton("🚀 Hemen Paylaş")
        self.btn_share_now.setStyleSheet("""
            QPushButton {
                background-color: #10b981; 
                color: white; 
                border-radius: 6px; 
                font-size: 14px; 
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #059669;
            }
        """)
        self.btn_share_now.setMinimumHeight(45)
        self.btn_share_now.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_share_now.clicked.connect(self.async_share_now)
        
        self.btn_schedule = QPushButton("📅 Zamanla ve Çalıştır")
        self.btn_schedule.setObjectName("primary_action")
        self.btn_schedule.setMinimumHeight(45)
        self.btn_schedule.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_schedule.clicked.connect(self.async_schedule_post)
        
        action_buttons_layout.addWidget(self.btn_share_now)
        action_buttons_layout.addWidget(self.btn_schedule)
        
        output_layout.addLayout(action_buttons_layout)

        content_layout.addWidget(output_group, stretch=2)

        layout.addLayout(content_layout)

        # Load Async Data gracefully after the window/loop initializes
        from PyQt6.QtCore import QTimer
        import asyncio
        QTimer.singleShot(0, lambda: asyncio.create_task(self.load_initial_data()))

    async def load_initial_data(self):
        try:
            from src.db.database import AsyncSessionLocal
            from src.db.models import BotAccount
            from sqlalchemy import select
            
            async with AsyncSessionLocal() as session:
                # Update Accounts dropdown
                b_stmt = select(BotAccount).where(BotAccount.is_active == True)
                b_result = await session.execute(b_stmt)
                bots = b_result.scalars().all()
                
                self.persona_combo.clear()
                for bot in bots:
                    self.persona_combo.addItem(f"@{bot.username}", userData=bot.id)
                if not bots:
                    self.persona_combo.addItem("Hesap Bulunamadı", userData=None)

                # Update Boost Bots list
                self.boost_list.clear()
                from PyQt6.QtWidgets import QListWidgetItem
                for bot in bots:
                    item = QListWidgetItem(f"@{bot.username}")
                    item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
                    item.setCheckState(Qt.CheckState.Checked)
                    self.boost_list.addItem(item)
                
                if not bots:
                    item = QListWidgetItem("Hedef Bot Bulunamadı")
                    item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsUserCheckable)
                    self.boost_list.addItem(item)
                    
        except Exception as e:
            print(f"Error loading DB data for AI Scheduler: {e}")

    @asyncSlot()
    async def generate_content(self):
        prompt = self.prompt_input.text().strip()
        if not prompt and not self.image_drop.image_path:
            QMessageBox.warning(self, "Eksik Girdi", "Lütfen bir komut yazın veya görsel yükleyin.")
            return

        bot_id = self.persona_combo.currentData()
        if not bot_id:
            QMessageBox.warning(self, "Hata", "Lütfen içerik üretimi için geçerli bir hesap seçin.")
            return

        self.btn_generate.setEnabled(False)
        self.btn_generate.setText("Gemini Düşünüyor...")
        
        try:
            from src.db.database import AsyncSessionLocal
            from src.db.models import BotAccount
            from sqlalchemy import select
            from sqlalchemy.orm import selectinload
            
            async with AsyncSessionLocal() as session:
                stmt = select(BotAccount).options(selectinload(BotAccount.persona)).where(BotAccount.id == bot_id)
                res = await session.execute(stmt)
                bot = res.scalars().first()
                if not bot or not bot.persona:
                    QMessageBox.warning(self, "Hata", "Seçili hesabın bir personası yok. Lütfen Hesap Ayarları'ndan persona seçin.")
                    return
                system_prompt = bot.persona.system_prompt
                
            from src.ai.gemini_client import GeminiEngine
            engine = GeminiEngine()

            if self.image_drop.image_path:
                from src.ai.persona import BotPersona
                temp_persona = BotPersona(
                    name=bot.username,
                    niche="Bilinmiyor",
                    system_prompt_header=system_prompt,
                    tone="Karakterine uygun"
                )
                output = await asyncio.to_thread(
                    engine.generate_vision_post,
                    self.image_drop.image_path,
                    prompt,
                    temp_persona
                )
                self.preview_box.setPlainText(output)
            else:
                data = await asyncio.to_thread(
                    engine.generate_optimized_engagement,
                    "ORIGINAL_POST",
                    280,
                    prompt,
                    system_prompt
                )
                if isinstance(data, dict):
                    self.preview_box.setPlainText(data.get("post_text", "Hata: Yanıt alınamadı."))
                else:
                    self.preview_box.setPlainText(str(data))
                    
        except Exception as e:
            QMessageBox.critical(self, "Hata", f"İçerik üretiminde hata: {str(e)}")
        finally:
            self.btn_generate.setEnabled(True)
            self.btn_generate.setText("✨ Gemini AI ile Oluştur")

    @asyncSlot()
    async def async_share_now(self):
        text = self.preview_box.toPlainText().strip()
        if not text:
            QMessageBox.warning(self, "Boş İçerik", "Lütfen önce içeriği oluşturun veya manuel bir şeyler yazın.")
            return
            
        bot_id = self.persona_combo.currentData()
        if not bot_id:
            QMessageBox.warning(self, "Hata", "Lütfen paylaşım için geçerli bir hesap seçin.")
            return

        is_boosted = self.boost_chk.isChecked()
        
        self.btn_share_now.setEnabled(False)
        self.btn_share_now.setText("İşleniyor...")
        
        try:
            from src.db.database import AsyncSessionLocal
            from src.db.models import ScheduledPost
            import json
            import datetime
            from datetime import timezone
            
            # Use UTC now
            dt_utc = datetime.datetime.now(timezone.utc)
            
            async with AsyncSessionLocal() as session:
                new_post = ScheduledPost(
                    content=text,
                    media_paths=json.dumps([self.image_drop.image_path]) if self.image_drop.image_path else "[]",
                    is_thread=len(text) > 280,
                    scheduled_time=dt_utc,
                    auto_boost_engagement=is_boosted,
                    bot_id=bot_id
                )
                session.add(new_post)
                await session.flush()
                post_id = new_post.id
                await session.commit()
                
            from src.core.task_routines import execute_scheduled_post
            execute_scheduled_post.delay(post_id)
                
            msg = f"Post başarıyla oluşturuldu!\nArka planda hemen paylaşılıyor.\n\nAgresif Boost: {'AÇIK' if is_boosted else 'KAPALI'}"
            QMessageBox.information(self, "İşlem Başarılı", msg)
            self.preview_box.clear()
            self.prompt_input.clear()
        except Exception as e:
            QMessageBox.critical(self, "Hata", f"Paylaşım başlatılamadı:\n{str(e)}")
        finally:
            self.btn_share_now.setEnabled(True)
            self.btn_share_now.setText("🚀 Hemen Paylaş")

    @asyncSlot()
    async def async_schedule_post(self):
        text = self.preview_box.toPlainText().strip()
        if not text:
            QMessageBox.warning(self, "Boş İçerik", "Lütfen önce içeriği oluşturun veya manuel bir şeyler yazın.")
            return
            
        bot_id = self.persona_combo.currentData()
        if not bot_id:
            QMessageBox.warning(self, "Hata", "Lütfen planlamak için geçerli bir hesap seçin.")
            return

        is_boosted = self.boost_chk.isChecked()
        dt_local = self.datetime_picker.dateTime().toPyDateTime()
        dt_str = dt_local.strftime("%Y-%m-%d %H:%M")
        
        # Determine UTC time for celery ETA
        import datetime
        dt_utc = dt_local.astimezone(datetime.timezone.utc)
        
        self.btn_schedule.setEnabled(False)
        self.btn_schedule.setText("Kaydediliyor...")
        
        try:
            from src.db.database import AsyncSessionLocal
            from src.db.models import ScheduledPost
            import json
            
            async with AsyncSessionLocal() as session:
                new_post = ScheduledPost(
                    content=text,
                    media_paths=json.dumps([self.image_drop.image_path]) if self.image_drop.image_path else "[]",
                    is_thread=len(text) > 280,
                    scheduled_time=dt_utc,
                    auto_boost_engagement=is_boosted,
                    bot_id=bot_id
                )
                session.add(new_post)
                await session.flush()
                post_id = new_post.id
                await session.commit()
                
            from src.core.task_routines import execute_scheduled_post
            execute_scheduled_post.apply_async(args=[post_id], eta=dt_utc)
                
            msg = f"Post şu tarihe planlandı ve veritabanına kaydedildi:\n{dt_str}\n\nAgresif Boost: {'AÇIK' if is_boosted else 'KAPALI'}"
            QMessageBox.information(self, "Sıraya Eklendi", msg)
            self.preview_box.clear()
            self.prompt_input.clear()
        except Exception as e:
            QMessageBox.critical(self, "Hata", f"Planlama kaydedilemedi:\n{str(e)}")
        finally:
            self.btn_schedule.setEnabled(True)
            self.btn_schedule.setText("📅 Zamanla ve Çalıştır")
