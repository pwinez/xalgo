import logging
import asyncio
from qasync import asyncSlot
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QTextEdit, QGroupBox, QFrame
)
from PyQt6.QtCore import Qt, pyqtSignal, QObject, QTimer

class LogEmitter(QObject):
    """Bridge for Python logging to emit signals to the GUI."""
    log_signal = pyqtSignal(str)

class GUILogHandler(logging.Handler):
    """Custom logging handler to route text to the QTextEdit."""
    def __init__(self, emitter):
        super().__init__()
        self.emitter = emitter
        self.setFormatter(logging.Formatter('%(asctime)s | %(levelname)s | %(message)s', '%H:%M:%S'))

    def emit(self, record):
        # Akıllı Filtreleme: Yalnızca kullanıcının ilgilendiği temel olayları ve hataları UI'a gönderir
        if record.levelno < logging.WARNING:
            msg_lower = record.getMessage().lower()
            whitelist = [
                "sıradaki hesap", "gerçek operasyon", "kotalar:", "kotalar",
                "timeline organik", "eylem tetiklendi", "okuma (dwell time)", 
                "işlem veritabanına kaydedildi", "yazılıyor", "[klavye", 
                "tahmini süre", "başarıyla dolduruldu", "sistem başlatıldı"
            ]
            
            # Sadece whitelist içindeki kelimeleri barındıran INFO loglarına izin ver
            if not any(w in msg_lower for w in whitelist):
                return
                
        msg = self.format(record)
        self.emitter.log_signal.emit(msg)


class SystemMonitorCard(QGroupBox):
    """Top bar component for live health metrics."""
    def __init__(self):
        super().__init__("Sistem Ağ Durumu")
        layout = QHBoxLayout(self)
        layout.setContentsMargins(30, 40, 30, 30)
        layout.setSpacing(30)
        
        self.db_badge = self._create_badge("🗄️ Veritabanı", False)
        self.redis_badge = self._create_badge("⚡ Redis Cache", False)
        self.worker_badge = self._create_badge("🧰 Celery Worker", False)
        
        layout.addWidget(self.db_badge)
        layout.addWidget(self.redis_badge)
        layout.addWidget(self.worker_badge)
        layout.addStretch()
        
        # Async Health Checker
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._trigger_poll)
        self.timer.start(5000)
        
        # Execute immediately on start
        QTimer.singleShot(0, self._trigger_poll)

    def _trigger_poll(self):
        import asyncio
        asyncio.create_task(self.poll_services())

    def _create_badge(self, name, state):
        badge = QLabel(f"{name}: {'Çevrimiçi' if state else 'Bağlanıyor...'}")
        badge.setObjectName("status_online" if state else "status_offline")
        badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        return badge

    def set_stats_callback(self, callback):
        self.stats_callback = callback

    def set_badge_state(self, badge, name, state):
        badge.setText(f"{name}: {'Çevrimiçi' if state else 'Hata'}")
        badge.setObjectName("status_online" if state else "status_offline")
        badge.style().unpolish(badge)
        badge.style().polish(badge)

    async def poll_services(self):
        # 1. Check PostgreSQL
        db_online = False
        try:
            from src.db.database import AsyncSessionLocal
            from sqlalchemy import text
            async with AsyncSessionLocal() as session:
                await session.execute(text("SELECT 1"))
            db_online = True
        except Exception:
            pass
            
        # 2. Check Redis
        redis_online = False
        try:
            import os
            import redis.asyncio as redis
            redis_url = os.getenv("REDIS_URL", "redis://localhost:6379/0")
            r = redis.from_url(redis_url)
            await r.ping()
            await r.close()
            redis_online = True
        except Exception:
            pass

        self.set_badge_state(self.db_badge, "🗄️ Veritabanı", db_online)
        self.set_badge_state(self.redis_badge, "⚡ Redis Cache", redis_online)
        self.set_badge_state(self.worker_badge, "🧰 Celery Worker", redis_online)

        # Trigger stats update if DB is online
        if db_online and hasattr(self, 'stats_callback') and self.stats_callback:
            await self.stats_callback()


class LiveTerminalStream(QGroupBox):
    """Displays real-time application logs."""
    def __init__(self):
        super().__init__("Canlı Log Akışı (Terminal)")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 30, 20, 20)
        
        self.terminal = QTextEdit()
        self.terminal.setReadOnly(True)
        # Deep dark styling wrapper for terminal aesthetic
        self.terminal.setStyleSheet("font-family: 'Consolas', 'Courier New', monospace; font-size: 13px; color: #a5d6ff; background-color: #090c10; border-radius: 8px; padding: 10px;")
        layout.addWidget(self.terminal)

        # Setup Logging integration
        self.emitter = LogEmitter()
        self.emitter.log_signal.connect(self.append_log)
        
        # We attach to the root logger for this demo
        handler = GUILogHandler(self.emitter)
        logging.getLogger().addHandler(handler)
        logging.getLogger().setLevel(logging.INFO)

    def append_log(self, text):
        self.terminal.append(text)
        # Auto-scroll to bottom
        scrollbar = self.terminal.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())


class DashboardTab(QWidget):
    """Module 1: General Overview (Dashboard)"""
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 30, 40, 30)
        layout.setSpacing(25)

        # Title
        title = QLabel("📊 Genel Bakış")
        title.setStyleSheet("font-size: 26px; font-weight: bold; color: #f1f5f9; margin-bottom: 5px;")
        layout.addWidget(title)
        
        # System Monitor
        self.monitor = SystemMonitorCard()
        layout.addWidget(self.monitor)
        
        # Placeholder for Charts
        chart_group = QGroupBox("İstatistikler (Canlı)")
        chart_layout = QVBoxLayout(chart_group)
        chart_layout.setContentsMargins(30, 30, 30, 30)
        self.chart_lbl = QLabel("Grafik motoru entegre edilecek.\n\nBugün: (Veri İndiriliyor...)")
        self.chart_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.chart_lbl.setStyleSheet("color: #e6edf3; font-size: 16px; font-weight: 500;")
        chart_layout.addWidget(self.chart_lbl)
        
        # Link monitor to tab logic
        self.monitor.set_stats_callback(self.update_live_stats)
        
        # Bottom half: Terminal
        self.terminal = LiveTerminalStream()
        
        # Assemble
        layout.addWidget(chart_group, stretch=1)
        layout.addWidget(self.terminal, stretch=2)

        # Inject an initial log
        logging.info("Sistem başlatıldı. X-Algorithm kuralları aktif...")

    async def update_live_stats(self):
        try:
            from src.db.database import AsyncSessionLocal
            from src.db.models import ActionLog, BotAccount
            from sqlalchemy import select, func
            import datetime
            
            # Start of today
            today = datetime.datetime.now(datetime.timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
            
            async with AsyncSessionLocal() as session:
                # Active bot count
                bot_q = await session.execute(select(func.count(BotAccount.id)).where(BotAccount.is_active == True))
                active_bots = bot_q.scalar_one_or_none() or 0
                
                # Action counts
                acts_q = await session.execute(
                    select(ActionLog.action_type, func.count(ActionLog.id))
                    .where(ActionLog.timestamp >= today)
                    .group_by(ActionLog.action_type)
                )
                counts = dict(acts_q.all())
                
                tweets = counts.get('tweet', 0)
                replies = counts.get('reply', 0)
                likes = counts.get('like', 0)
                reposts = counts.get('repost', 0)
                
            self.chart_lbl.setText(
                f"Ağdaki Aktif Bot Sayısı: {active_bots}\n\n"
                f"Bugün Gerçekleşen Etkileşimler:\n"
                f"📢 {tweets} Özgün Tweet | 💬 {replies} Yorum | 👍 {likes} Beğeni | 🔁 {reposts} RT"
            )
        except Exception as e:
            logging.error(f"Stat güncelleme hatası: {e}")
