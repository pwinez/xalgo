import asyncio
import json
from src.ai.gemini_client import GeminiEngine
from qasync import asyncSlot
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QGroupBox, QLineEdit, QTextEdit,
    QScrollArea, QMessageBox, QProgressBar
)
from src.browser.browser_manager import BrowserManager
import requests
from bs4 import BeautifulSoup
import requests
from bs4 import BeautifulSoup
from PyQt6.QtCore import Qt

class PersonaBuilderTab(QWidget):
    """Module 5: Persona Oluşturucu ve Stil Klonlama"""
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 20, 30, 20)
        layout.setSpacing(15)

        # TITLE
        header_layout = QHBoxLayout()
        title = QLabel("🎭 Persona Oluşturucu ve Stil Klonlama")
        title.setStyleSheet("font-size: 24px; font-weight: bold; color: #f1f5f9;")
        header_layout.addWidget(title)
        header_layout.addStretch()
        layout.addLayout(header_layout)

        # MAIN CONTENT
        content_layout = QHBoxLayout()
        content_layout.setSpacing(20)

        # ==========================================
        # LEFT COLUMN (Inputs & Scraper Panel)
        # ==========================================
        left_col = QVBoxLayout()
        
        info_group = QGroupBox("Karakter Temeli")
        info_layout = QVBoxLayout(info_group)
        info_layout.setContentsMargins(30, 40, 30, 30)
        info_layout.setSpacing(15)
        
        info_layout.addWidget(QLabel("Persona Adı (Örn: Agresif Kripto Analisti):"))
        self.persona_name = QLineEdit()
        self.persona_name.setPlaceholderText("Bu karaktere bir isim verin...")
        info_layout.addWidget(self.persona_name)
        
        left_col.addWidget(info_group)

        # Links Group
        links_group = QGroupBox("Örnek Tweet Linkleri (Kaynak Veri)")
        links_layout = QVBoxLayout(links_group)
        links_layout.setContentsMargins(30, 40, 30, 30)
        links_layout.setSpacing(15)
        
        links_desc = QLabel("Botun klonlamasını istediğiniz yazım tarzına ait gerçek X gönderilerini ekleyin. Gemini AI bu postları okuyup yazarın ses tonunu çıkaracaktır.")
        links_desc.setWordWrap(True)
        links_desc.setStyleSheet("color: #94a3b8; font-size: 13px; margin-bottom: 10px;")
        links_layout.addWidget(links_desc)

        # Scrollable area for dynamically adding links
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setStyleSheet("QScrollArea { border: none; background-color: transparent; }")
        
        self.links_container = QWidget()
        self.links_vbox = QVBoxLayout(self.links_container)
        self.links_vbox.setContentsMargins(10, 10, 10, 10)
        self.links_vbox.setSpacing(20)
        
        self.link_inputs = []
        # Add 4 default inputs
        for _ in range(4):
            self.add_link_input()
            
        self.links_vbox.addStretch()
        self.scroll_area.setWidget(self.links_container)
        links_layout.addWidget(self.scroll_area)

        # Add Row Button
        btn_add_link = QPushButton("+ Yeni Link Satırı Ekle")
        btn_add_link.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_add_link.setStyleSheet("""
            QPushButton { background-color: transparent; border: 1px dashed #484f58; border-radius: 6px; padding: 10px; color: #8b949e; font-weight: bold;}
            QPushButton:hover { background-color: rgba(139, 148, 158, 0.1); border-color: #8b949e; color: #c9d1d9;}
        """)
        btn_add_link.clicked.connect(self.add_link_input)
        links_layout.addWidget(btn_add_link)
        
        left_col.addWidget(links_group)

        # Action Button & Progress
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 0) # Indeterminate mode for loading
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setFixedHeight(4)
        self.progress_bar.setVisible(False)
        self.progress_bar.setStyleSheet("""
            QProgressBar { background-color: #1a1d27; border: none; border-radius: 2px; }
            QProgressBar::chunk { background-color: #58a6ff; border-radius: 2px; }
        """)
        left_col.addWidget(self.progress_bar)

        self.btn_analyze = QPushButton("🧠 Karakteri Analiz Et (Gemini)")
        self.btn_analyze.setObjectName("primary_action")
        self.btn_analyze.setMinimumHeight(45)
        self.btn_analyze.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_analyze.clicked.connect(self.analyze_persona)
        left_col.addWidget(self.btn_analyze)


        # ==========================================
        # RIGHT COLUMN (AI Output & Edit)
        # ==========================================
        right_col = QVBoxLayout()
        
        output_group = QGroupBox("AI Persona Çıktısı (Sistem Komutu)")
        output_layout = QVBoxLayout(output_group)
        output_layout.setContentsMargins(30, 40, 30, 30)
        output_layout.setSpacing(20)
        
        out_desc = QLabel("Yapay zekanın çıkardığı 'Sistem Komutu (System Prompt)'. Bu kural listesini manuel olarak düzenleyebilir ve daha sonra botlara atayabilirsiniz.")
        out_desc.setWordWrap(True)
        out_desc.setStyleSheet("color: #94a3b8; font-size: 13px; margin-bottom: 5px;")
        output_layout.addWidget(out_desc)
        
        self.output_box = QTextEdit()
        self.output_box.setStyleSheet("font-family: Consolas, monospace; font-size: 14px; line-height: 1.6; background-color: #090c10; padding: 15px; border-radius: 8px;")
        self.output_box.setPlaceholderText("Verilen linklerdeki metinler okunduktan sonra Gemini'nin çıkaracağı karakter formatı buraya yansıyacaktır...")
        output_layout.addWidget(self.output_box)
        
        self.btn_save = QPushButton("💾 Personayı Kaydet")
        self.btn_save.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_save.setStyleSheet("""
            QPushButton { background-color: #238636; color: #ffffff; border-radius: 6px; padding: 12px; font-weight: bold; font-size: 14px; }
            QPushButton:hover { background-color: #2ea043; }
        """)
        self.btn_save.clicked.connect(self.async_save_persona)
        output_layout.addWidget(self.btn_save)
        
        right_col.addWidget(output_group)

        # Assemble layout
        content_layout.addLayout(left_col, stretch=1)
        content_layout.addLayout(right_col, stretch=1)
        layout.addLayout(content_layout)

    def add_link_input(self):
        input_field = QLineEdit()
        input_field.setMinimumHeight(42)
        input_field.setStyleSheet("padding: 8px 12px; font-size: 14px;")
        input_field.setPlaceholderText("Link veya Metin Yapıştırın (Örn: https://x.com/...)")
        # Insert before the stretch
        count = self.links_vbox.count()
        self.links_vbox.insertWidget(count - 1, input_field)
        self.link_inputs.append(input_field)

    @asyncSlot()
    async def analyze_persona(self):
        name = self.persona_name.text().strip()
        links = [inp.text().strip() for inp in self.link_inputs if inp.text().strip()]
        
        if not name:
            QMessageBox.warning(self, "Hata", "Lütfen personaya bir ad verin.")
            return
            
        if len(links) < 2:
            QMessageBox.warning(self, "Hata", "Doğru bir analiz için en az 2-3 adet örnek tweet girmelisiniz.")
            return

        # UI State: Loading
        self.btn_analyze.setEnabled(False)
        self.btn_analyze.setText("🔍 Tweetler Okunuyor ve Analiz Ediliyor...")
        self.progress_bar.setVisible(True)
        self.output_box.setPlainText("")
        
        # Simulate Network Request and Gemini Generation
        try:
            # Determine if inputs are links or raw text, and scrape if necessary using Playwright
            processed_texts = []
            has_links = any(c.startswith("http://") or c.startswith("https://") for c in links)
            
            if has_links:
                self.btn_analyze.setText("🌐 Linkler Taranıyor (Playwright Başlatıldı)...")
                manager = BrowserManager()
                try:
                    page = await manager.init_browser(headless=True)
                    for content in links:
                        if content.startswith("http://") or content.startswith("https://"):
                            try:
                                await page.goto(content, wait_until="domcontentloaded")
                                # Wait for the tweet article to render (up to 8 seconds)
                                element = await page.wait_for_selector("article", timeout=8000)
                                if element:
                                    text = await element.inner_text()
                                    processed_texts.append(text)
                                else:
                                    # Fallback to title
                                    title = await page.title()
                                    processed_texts.append(title)
                            except Exception as e:
                                print(f"Scrape failed for {content}: {e}")
                                processed_texts.append(content)
                        else:
                            processed_texts.append(content)
                finally:
                    await manager.close()
            else:
                processed_texts = links

            self.btn_analyze.setText("🧠 Gemini'ye Sistem Komutu Ürettiriliyor...")
            
            # Run the AI generation in a separate thread so it doesn't block the UI
            loop = asyncio.get_event_loop()
            engine = GeminiEngine()
            
            # Generate the raw JSON profile string using the newly processed texts
            raw_json_response = await loop.run_in_executor(None, engine.generate_persona_profile, processed_texts)
            
            try:
                # Strip markdown code blocks if gemini wrapped the response
                clean_json = raw_json_response.replace('```json', '').replace('```', '').strip()
                persona_data = json.loads(clean_json)
                
                # Format the JSON into a highly readable System Instruction prompt
                formatted_output = f"Sistem Komutu (System Prompt): {persona_data.get('persona_name', name)}\n\n"
                formatted_output += f"Karakteristik Özellikler:\n- " + "\n- ".join(persona_data.get('personality_traits', [])) + "\n\n"
                formatted_output += f"Ses Tonu:\n{persona_data.get('tone_and_voice', '')}\n\n"
                formatted_output += f"Yazım Alışkanlıkları:\n{persona_data.get('formatting_quirks', '')}\n\n"
                formatted_output += f"Sık Kullanılan Kelimeler:\n- " + "\n- ".join(persona_data.get('frequent_vocabulary', [])) + "\n\n"
                formatted_output += f"Yasaklı Kelimeler (ASLA KULLANMA):\n- " + "\n- ".join(persona_data.get('forbidden_words', [])) + "\n\n"
                formatted_output += f"İnançlar ve Ön Yargılar:\n{persona_data.get('core_beliefs_and_biases', '')}\n\n"
                formatted_output += f"Etkileşim Stratejisi:\n{persona_data.get('engagement_strategy', '')}\n\n"
                formatted_output += f"--- NİHAİ SİSTEM KOMUTU (AI İÇİN) ---\n"
                formatted_output += f"{persona_data.get('master_system_instruction', '')}\n"
                
                self.output_box.setPlainText(formatted_output)
            except json.JSONDecodeError as e:
                # Fallback if Gemini failed to return strict JSON
                self.output_box.setPlainText(f"Yapay zeka JSON formatında yanıt veremedi. Ham Yanıt:\n\n{raw_json_response}")
            
        finally:
            self.btn_analyze.setEnabled(True)
            self.btn_analyze.setText("🧠 Karakteri Analiz Et (Gemini)")
            self.progress_bar.setVisible(False)

    @asyncSlot()
    async def async_save_persona(self):
        prompt = self.output_box.toPlainText().strip()
        name = self.persona_name.text().strip()
        
        if not prompt:
            QMessageBox.warning(self, "Hata", "Kaydedilecek bir persona metni bulunamadı. Lütfen önce analiz edin.")
            return
        if not name:
            QMessageBox.warning(self, "Hata", "Lütfen personaya bir ad verin.")
            return

        self.btn_save.setEnabled(False)
        self.btn_save.setText("Kaydediliyor...")

        try:
            from src.db.database import AsyncSessionLocal
            from src.db.models import PersonaProfile
            
            async with AsyncSessionLocal() as session:
                new_persona = PersonaProfile(
                    name=name,
                    system_prompt=prompt
                )
                session.add(new_persona)
                await session.commit()
                
            QMessageBox.information(self, "Başarılı", f"'{name}' sisteme kaydedildi! Artık diğer modüllerde bu karakteri seçebilirsiniz.")
            self.persona_name.clear()
            self.output_box.clear()
        except Exception as e:
            QMessageBox.critical(self, "Veritabanı Hatası", f"Kayıt işlemi başarısız oldu:\n{str(e)}")
        finally:
            self.btn_save.setEnabled(True)
            self.btn_save.setText("💾 Personayı Kaydet")
