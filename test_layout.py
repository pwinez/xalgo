import sys
import asyncio
asyncio.create_task = lambda x: None

from PyQt6.QtWidgets import QApplication, QLabel
from src.ui.modules.auto_engagement_tab import AutoEngagementTab

app = QApplication(sys.argv)

with open("src/ui/theme.qss", "r", encoding="utf-8") as f:
    app.setStyleSheet(f.read())

tab = AutoEngagementTab()
tab.resize(1000, 800)
tab.show()

def inspect():
    with open("debug.txt", "w", encoding="utf-8") as f:
        tg = tab.radio_timeline.parentWidget()
        f.write(f"target_group height: {tg.height()}\n")
        f.write(f"radio_timeline geometry: {tab.radio_timeline.geometry()}, isVisible: {tab.radio_timeline.isVisible()}\n")
        f.write(f"chk_master_like geometry: {tab.chk_master_like.geometry()}, isVisible: {tab.chk_master_like.isVisible()}\n")
        
        for child in tg.findChildren(QLabel):
            f.write(f"QLabel '{child.text()[:20]}': geometry={child.geometry()}, isVisible={child.isVisible()}\n")
    app.quit()

from PyQt6.QtCore import QTimer
QTimer.singleShot(1000, inspect)
app.exec()
