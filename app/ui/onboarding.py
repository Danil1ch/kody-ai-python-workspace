"""
Kody Onboarding — polished PyQt6, интеграция в приложение.

onboarding_complete, AIClient.test_connection, PROVIDERS, UserProfile / Config.
"""

from __future__ import annotations

import datetime
import sys
from typing import Any

from math import ceil

from PyQt6.QtCore import (
    QByteArray,
    QEasingCurve,
    QPoint,
    QPointF,
    QPropertyAnimation,
    QRectF,
    QSize,
    QTimer,
    QThread,
    Qt,
    pyqtSignal,
)
from PyQt6.QtGui import (
    QAction,
    QColor,
    QCursor,
    QFont,
    QFontMetricsF,
    QIcon,
    QPainter,
    QPainterPath,
    QPixmap,
    QPen,
)
from PyQt6.QtSvg import QSvgRenderer
from PyQt6.QtWidgets import (
    QApplication,
    QComboBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from app.ai.client import AIClient
from app.ai.model_loader import (
    AMBIGUOUS_OAI_PROVIDERS,
    fetch_models,
    get_default_model,
    get_fallback_models,
    resolve_provider_from_key,
)
from app.ai.provider_catalog import PROVIDER_LABELS, PROVIDER_ORDER
from app.ai.providers import PROVIDERS
from app.storage.models import Config, UserProfile

PROFILE_GOALS = {
    "automation": "Автоматизация рутины",
    "apps": "Делать приложения",
    "understand_ai": "Разобраться в коде от нейросетей",
    "bots": "Боты и скрипты",
    "curiosity": "Просто интересно",
}
PROFILE_LEVELS = {
    "beginner": "Полный новичок",
    "vibe_coder": "Копирую из AI и запускаю",
    "intermediate": "Иногда понимаю что происходит",
    "struggling": "Пишу сам, но с трудом",
}
PROFILE_STYLES = {
    "analogies": "Через аналогии из жизни",
    "strict": "Строгие определения",
    "humor": "С юмором",
    "brief": "Коротко и по делу",
}

EYE_OPEN_SVG = b"""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#8b949e" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
  <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/>
  <circle cx="12" cy="12" r="3"/>
</svg>
"""

EYE_CLOSED_SVG = b"""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#8b949e" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
  <path d="M17.94 17.94A10.07 10.07 0 0 1 12 20c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a18.5 18.5 0 0 1-2.16 3.19"/>
  <line x1="1" y1="1" x2="23" y2="23"/>
</svg>
"""

# SVG из сохранённой версии (иконки карточек + ключ API)
KEY_SLOT_SVG = b"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#9eb0c8" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="M21 2l-2 2m-7.61 7.61a5.5 5.5 0 1 1-7.778 7.778 5.5 5.5 0 0 1 7.777-7.777zm0 0L15.5 7.5m0 0l3 3L22 7l-3-3m-3.5 3.5L19 4"/></svg>"""

CHOICE_ICONS: dict[str, bytes] = {
    "automation": b"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#9eb0c8" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="M13 2L3 14h9l-1 8 10-12h-9l1-8z"/></svg>""",
    "apps": b"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#9eb0c8" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="3" width="20" height="14" rx="2"/><path d="M8 21h8m-4-4v4"/></svg>""",
    "understand_ai": b"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#9eb0c8" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="m12 3-1.9 5.8a2 2 0 0 1-1.3 1.3L3 12l5.8 1.9a2 2 0 0 1 1.3 1.3L12 21l1.9-5.8a2 2 0 0 1 1.3-1.3L21 12l-5.8-1.9a2 2 0 0 1-1.3-1.3L12 3Z"/></svg>""",
    "curiosity": b"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#9eb0c8" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="M9 18h6M10 22h4M12 2v1m-6 9H5m14 0h-1m-1.29-5.29L17 5.29M6.34 17.66l-.7-.7m12.02 0l-.7.7M7 12a5 5 0 1 1 10 0c0 2.5-2 4-4 5l-1 1-1-1c-2-1-4-2.5-4-5z"/></svg>""",
    "bots": b"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#9eb0c8" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><rect x="5" y="8" width="14" height="12" rx="2"/><path d="M9 8V6a3 3 0 0 1 6 0v2M9 15h.01M15 15h.01M12 8v4"/></svg>""",
    "beginner": b"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#9eb0c8" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="M12 19V5M5 12l7-7 7 7"/></svg>""",
    "vibe_coder": b"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#9eb0c8" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="M9 5H7a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V7a2 2 0 0 0-2-2h-2M9 5a2 2 0 0 0 2 2h2a2 2 0 0 0 2-2M9 5a2 2 0 1 1 4 0"/><path d="M9 12h6M9 16h4"/></svg>""",
    "intermediate": b"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#9eb0c8" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8"/><path d="M21 21 16.65 16.65"/></svg>""",
    "struggling": b"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#9eb0c8" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="M12 19l7-7 3 3-7 7-3-3z"/><path d="M18 13l-1.5-7.5L2 2l3.5 14.5L13 18l5-5zM2 2l7.586 7.586"/><circle cx="11" cy="11" r="2"/></svg>""",
    "analogies": b"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#9eb0c8" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><path d="M2 12h20M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/></svg>""",
    "strict": b"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#9eb0c8" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/><path d="M8 7h8M8 11h6"/></svg>""",
    "humor": b"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#9eb0c8" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><path d="M8 14s1.5 2 4 2 4-2 4-2M9 9h.01M15 9h.01"/></svg>""",
    "brief": b"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#9eb0c8" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="M13 2L3 14h8l-1 8 10-12h-7l1-8z"/></svg>""",
}


APP_QSS = """
QWidget {
    background: transparent;
    color: #e0e0e0;
    font-family: "Segoe UI", "Inter", "Arial";
}
QWidget#KodyWelcomeWordmark {
    background: transparent;
    border: none;
    padding: 0;
    margin: 0;
}
QLabel#OnboardingNameTitle {
    color: #e8e8e8;
    font-size: 30px;
    font-weight: 700;
    letter-spacing: -0.35px;
}
QFrame#OnboardingNameAccent {
    background-color: #007acc;
    border: none;
    border-radius: 2px;
}
QPushButton {
    outline: none;
}
QPushButton#PrimaryButton {
    background: #007acc;
    color: #ffffff;
    border: none;
    border-radius: 8px;
    padding: 10px 24px;
    font-size: 14px;
    font-weight: 600;
}
QPushButton#PrimaryButton:hover {
    background: #0090e0;
}
QPushButton#PrimaryButton:pressed {
    background: #006cb8;
}
QPushButton#PrimaryButton:disabled {
    background: #1a1a1a;
    color: #333333;
    border: 1px solid #222222;
}
QPushButton#BackButton {
    background: transparent;
    border: none;
    color: #444444;
    font-size: 14px;
    padding: 8px 0;
}
QPushButton#BackButton:hover {
    color: #e0e0e0;
}
QPushButton#TestButton {
    background: #141414;
    border: 1px solid #222222;
    border-radius: 8px;
    color: #606060;
    font-size: 14px;
    font-weight: 500;
}
QPushButton#TestButton:hover {
    border-color: #007acc;
    color: #ffffff;
}
QPushButton#WindowCloseButton {
    background: transparent;
    border: none;
    color: #444444;
    border-radius: 6px;
    font-size: 13px;
}
QPushButton#WindowCloseButton:hover {
    background: #301313;
    color: #ff6b6b;
}
QFrame#PickerBox {
    background: #141414;
    border: 1px solid #222222;
    border-radius: 10px;
}
QFrame#PickerBox:hover {
    border-color: #2a2a2a;
}
QFrame#PickerBox QLabel#PickerLabel {
    color: #606060;
    font-size: 11px;
    font-weight: 650;
    letter-spacing: 0.4px;
    text-transform: uppercase;
}
QFrame#ProviderStatusBox {
    background: #121212;
    border: 1px solid #222222;
    border-radius: 10px;
}
QFrame#ProviderStatusBox:hover {
    border-color: #2a2a2a;
}
QComboBox#CompactProviderCombo {
    background: #141414;
    border: 1px solid #2a2a2a;
    border-radius: 7px;
    padding: 0 28px 0 10px;
    min-height: 30px;
    max-height: 30px;
    color: #d4d4d4;
    font-size: 12px;
}
QComboBox#CompactProviderCombo:hover {
    border-color: #3d4d60;
}
QComboBox {
    background: transparent;
    border: none;
    padding: 0 32px 0 0;
    min-height: 30px;
    color: #c8c8c8;
    font-size: 13px;
}
QComboBox:hover {
    color: #ffffff;
}
QComboBox:focus {
    color: #ffffff;
}
QComboBox::drop-down {
    border: none;
    width: 30px;
}
QComboBox::down-arrow {
    image: none;
}
QComboBox QAbstractItemView {
    background: #141414;
    color: #d4d4d4;
    border: 1px solid #2a2a2a;
    selection-background-color: #0f1f2e;
    selection-color: #ffffff;
    padding: 6px;
    outline: none;
}
QLineEdit {
    background: transparent;
    border: none;
    color: #d4d4d4;
    font-family: "Cascadia Mono", "Consolas", monospace;
    font-size: 13px;
    selection-background-color: #007acc;
}
QLineEdit#ApiKeyField {
    font-size: 14px;
    min-height: 28px;
}
QLineEdit::placeholder {
    color: #5a5a5a;
}
"""


def svg_to_pixmap(svg_bytes: bytes, size: int) -> QPixmap:
    renderer = QSvgRenderer(QByteArray(svg_bytes))
    pm = QPixmap(size, size)
    pm.fill(Qt.GlobalColor.transparent)
    p = QPainter(pm)
    renderer.render(p)
    p.end()
    return pm


def create_svg_icon(svg_bytes: bytes) -> QIcon:
    renderer = QSvgRenderer(QByteArray(svg_bytes))
    pixmap = QPixmap(20, 20)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    renderer.render(painter)
    painter.end()
    return QIcon(pixmap)


class ConnectionTestWorker(QThread):
    finished_test = pyqtSignal(bool, str)

    def __init__(self, cfg: Config, parent: QWidget | None = None):
        super().__init__(parent)
        self._cfg = cfg

    def run(self) -> None:
        try:
            client = AIClient(self._cfg)
            ok, msg = client.test_connection()
            self.finished_test.emit(ok, msg)
        except Exception as exc:
            self.finished_test.emit(False, str(exc))


class ModelLoadWorker(QThread):
    models_loaded = pyqtSignal(list, str, bool, int)

    def __init__(self, provider: str, api_key: str, req_id: int, parent: QWidget | None = None):
        super().__init__(parent)
        self._provider = provider
        self._api_key = api_key
        self._req_id = req_id

    def run(self) -> None:
        models, source, live_ok = fetch_models(self._provider, self._api_key)
        self.models_loaded.emit(models, source, live_ok, self._req_id)


class KodyComboBox(QComboBox):
    """QComboBox with a painted chevron so the dropdown always looks intentional."""

    def paintEvent(self, event):
        super().paintEvent(event)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        pen = QPen(QColor("#7a7f87"), 1.7)
        painter.setPen(pen)
        x = self.width() - 18
        y = self.height() // 2 - 2
        painter.drawLine(x - 5, y, x, y + 5)
        painter.drawLine(x, y + 5, x + 5, y)
        painter.end()


class CardWidget(QFrame):
    clicked = pyqtSignal()

    _ACCENT_W = 3
    _CARD_RADIUS = 12
    _BORDER_W = 1

    def __init__(
        self,
        icon_svg: bytes,
        main_text: str,
        subtitle: str,
        group_name: str,
        value_key: str,
        featured: bool = False,
    ):
        super().__init__()
        self.group_name = group_name
        self.value_key = value_key
        self.featured = featured
        self._selected = False
        self.setObjectName("ChoiceCard")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.setFixedHeight(96 if featured else 88)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        body = QHBoxLayout()
        # Было: колонка 3px + отступ 16; акцент теперь рисуется в paintEvent родителя.
        body.setContentsMargins(16 + self._ACCENT_W, 14, 16, 14)
        body.setSpacing(14)
        root.addLayout(body, 1)

        self.icon_box = QFrame()
        self.icon_box.setObjectName("CardIconBox")
        self.icon_box.setFixedSize(38, 38)
        icon_layout = QHBoxLayout(self.icon_box)
        icon_layout.setContentsMargins(0, 0, 0, 0)
        icon_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_lbl = QLabel()
        icon_lbl.setObjectName("CardIcon")
        icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_lbl.setPixmap(svg_to_pixmap(icon_svg, 22))
        icon_lbl.setStyleSheet("background: transparent;")
        icon_layout.addWidget(icon_lbl)
        body.addWidget(self.icon_box)

        text_box = QVBoxLayout()
        text_box.setContentsMargins(0, 0, 0, 0)
        text_box.setSpacing(4)
        body.addLayout(text_box, 1)

        self.text_lbl = QLabel(main_text)
        self.text_lbl.setObjectName("CardText")
        self.text_lbl.setWordWrap(True)
        text_box.addWidget(self.text_lbl)

        self.sub_lbl = QLabel(subtitle)
        self.sub_lbl.setObjectName("CardSubText")
        self.sub_lbl.setWordWrap(True)
        text_box.addWidget(self.sub_lbl)

        self.check_lbl = QLabel("✓")
        self.check_lbl.setObjectName("CardCheck")
        self.check_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.check_lbl.setFixedSize(22, 22)
        body.addWidget(self.check_lbl)

        self._apply_state()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()
        super().mousePressEvent(event)

    def set_selected(self, state: bool) -> None:
        self._selected = state
        self._apply_state()

    def _apply_state(self) -> None:
        self.setProperty("selected", self._selected)
        self.setProperty("featured", self.featured)
        self.check_lbl.setVisible(self._selected)
        self.setStyleSheet(
            """
            QFrame#ChoiceCard {
                background: #141414;
                border: 1px solid #222222;
                border-radius: 12px;
            }
            QFrame#ChoiceCard:hover {
                background: #1a1f26;
                border-color: #3d4d60;
            }
            QFrame#ChoiceCard:hover QFrame#CardIconBox {
                background: #222830;
                border-color: #354556;
            }
            QFrame#ChoiceCard[selected="true"] {
                background: #0f1f2e;
                border: 1px solid #1a4a6e;
            }
            QFrame#ChoiceCard[selected="true"]:hover {
                background: #0f1f2e;
                border-color: #1a4a6e;
            }
            QFrame#ChoiceCard[selected="true"]:hover QFrame#CardIconBox {
                background: #10263a;
                border-color: #1e5a86;
            }
            QFrame#CardIconBox {
                background: #1a1a1a;
                border: 1px solid #242424;
                border-radius: 10px;
            }
            QFrame#ChoiceCard[selected="true"] QFrame#CardIconBox {
                background: #10263a;
                border: 1px solid #1e5a86;
            }
            QLabel#CardIcon {
                background: transparent;
                min-width: 22px;
                min-height: 22px;
            }
            QLabel#CardText {
                color: #e0e0e0;
                font-size: 14px;
                font-weight: 650;
                background: transparent;
            }
            QLabel#CardSubText {
                color: #6f7782;
                font-size: 12px;
                font-weight: 450;
                line-height: 130%;
                background: transparent;
            }
            QFrame#ChoiceCard[selected="true"] QLabel#CardText {
                color: #ffffff;
            }
            QFrame#ChoiceCard[selected="true"] QLabel#CardSubText {
                color: #9cb8d2;
            }
            QLabel#CardCheck {
                color: #007acc;
                border: 1px solid #1e5a86;
                border-radius: 11px;
                background: #10263a;
                font-size: 14px;
                font-weight: 800;
            }
            """
        )
        self.style().unpolish(self)
        self.style().polish(self)
        self.update()

    def paintEvent(self, event) -> None:
        super().paintEvent(event)
        if not self._selected:
            return
        bw = self._BORDER_W
        br = self._CARD_RADIUS
        inner_r = max(0.0, float(br - bw))
        inner = QRectF(self.rect()).adjusted(bw, bw, -bw, -bw)
        clip = QPainterPath()
        clip.addRoundedRect(inner, inner_r, inner_r)
        with QPainter(self) as painter:
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            painter.setClipPath(clip)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor("#007acc"))
            painter.drawRect(QRectF(bw, bw, float(self._ACCENT_W), inner.height()))


class OnboardingProgressBar(QWidget):
    """Ряд индикаторов шагов; отрисовка в paintEvent (без анимации minimumWidth)."""

    _DOT_W = 6
    _ACTIVE_W = 24
    _GAP = 8
    _PILL_H = 6
    _RADIUS = 3

    def __init__(self, count: int, parent: QWidget | None = None):
        super().__init__(parent)
        self._count = max(1, count)
        self._active = 0
        tw = self._track_width()
        self.setFixedSize(tw, self._PILL_H)

    def _track_width(self) -> int:
        if self._count < 1:
            return 0
        return (self._count - 1) * self._DOT_W + self._ACTIVE_W + (self._count - 1) * self._GAP

    def sizeHint(self) -> QSize:
        return QSize(self._track_width(), self._PILL_H)

    def minimumSizeHint(self) -> QSize:
        return self.sizeHint()

    def set_active(self, index: int) -> None:
        index = max(0, min(index, self._count - 1))
        if index == self._active:
            return
        self._active = index
        self.update()

    def paintEvent(self, event) -> None:
        with QPainter(self) as painter:
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            total_w = self._track_width()
            x = (self.width() - total_w) * 0.5
            y = (self.height() - self._PILL_H) * 0.5
            for i in range(self._count):
                w = float(self._ACTIVE_W if i == self._active else self._DOT_W)
                color = QColor("#007acc") if i == self._active else QColor("#222222")
                painter.setBrush(color)
                painter.setPen(Qt.PenStyle.NoPen)
                painter.drawRoundedRect(
                    QRectF(x, y, w, float(self._PILL_H)),
                    self._RADIUS,
                    self._RADIUS,
                )
                x += w
                if i < self._count - 1:
                    x += self._GAP


class TitleBar(QWidget):
    def __init__(self, parent: QWidget):
        super().__init__(parent)
        self._parent = parent
        self._drag_pos: QPoint | None = None
        self.setFixedHeight(36)
        self.setStyleSheet("background: #0d0d0d; border-bottom: 1px solid #141414;")

        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 0, 16, 0)
        layout.setSpacing(0)

        layout.addStretch(1)

        close_btn = QPushButton("✕")
        close_btn.setObjectName("WindowCloseButton")
        close_btn.setFixedSize(28, 28)
        close_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        close_btn.clicked.connect(parent.close)
        layout.addWidget(close_btn)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_pos = event.globalPosition().toPoint()

    def mouseMoveEvent(self, event):
        if self._drag_pos is not None:
            new_pos = event.globalPosition().toPoint()
            self._parent.move(self._parent.pos() + (new_pos - self._drag_pos))
            self._drag_pos = new_pos

    def mouseReleaseEvent(self, event):
        self._drag_pos = None


class KodyWelcomeWordmark(QWidget):
    """Логотип целиком в paintEvent: сначала «Kody» серым, затем «K» синим поверх — кернинг как у целого слова."""

    _UNDER_GAP = 8
    _UNDER_H = 3
    _UNDER_W = 40

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("KodyWelcomeWordmark")
        self.setAttribute(Qt.WidgetAttribute.WA_OpaquePaintEvent, False)
        self.setSizePolicy(QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Fixed)
        f = self._logo_font()
        fm = QFontMetricsF(f)
        pad_t = 4
        self._baseline = pad_t + fm.ascent()
        # Высота только до нижней границы синей черты (+ пару px), без лишнего «хвоста»:
        line_bottom = self._baseline + float(fm.descent()) + float(self._UNDER_GAP) + float(self._UNDER_H)
        self._w = int(ceil(fm.horizontalAdvance("Kody") + 6))
        self._h = int(ceil(line_bottom + 4))
        self.setFixedSize(self._w, self._h)

    def _logo_font(self) -> QFont:
        f = QFont("Segoe UI")
        f.setPixelSize(64)
        f.setWeight(QFont.Weight.Black)
        f.setStyleStrategy(
            QFont.StyleStrategy.PreferAntialias | QFont.StyleStrategy.PreferQuality
        )
        f.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, -1.0)
        return f

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)
        f = self._logo_font()
        painter.setFont(f)
        fm = QFontMetricsF(f)
        y = float(self._baseline)
        painter.setPen(QColor("#e0e0e0"))
        painter.drawText(QPointF(0, y), "Kody")
        painter.setPen(QColor("#007acc"))
        painter.drawText(QPointF(0, y), "K")

        line_x = 0.0
        line_w = min(float(self._UNDER_W), float(fm.horizontalAdvance("K")))
        line_y = y + float(fm.descent()) + float(self._UNDER_GAP)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#e0e0e0"))
        painter.drawRect(QRectF(line_x, line_y, line_w, float(self._UNDER_H)))


class OnboardingWindow(QWidget):
    onboarding_complete = pyqtSignal(dict)

    _TEXT: dict[str, dict[str, str]] = {
        "ru": {
            "welcome_subtitle": "Научись понимать код как профи",
            "welcome_hint": "Специально для тех кто пишет код с нейросетями",
            "welcome_start": "Начать →",
            "api_title": "Подключи AI",
            "api_subtitle": "Вставь ключ — провайдер определится автоматически",
            "picker_provider": "ПРОВАЙДЕР",
            "picker_model": "МОДЕЛЬ",
            "api_key_label": "API-КЛЮЧ",
            "api_key_placeholder": "sk-or-v1-... или AIza... или sk-ant-...",
            "btn_test": "Проверить подключение",
            "btn_finish": "Завершить →",
            "btn_back": "← Назад",
            "ph_no_provider": "Сначала укажи провайдера",
            "ph_loading": "Загружаю модели...",
            "ph_no_models": "Модели не найдены",
            "ph_ollama_none": "Модели Ollama не найдены",
            "default_name": "Студент",
            "edit": "Изменить",
            "choose": "Выбрать",
            "connect_in_progress": "Подключаюсь...",
            "connected_ok": "✓ Подключено",
            "pick_provider_model_first": "✗ Сначала выбери провайдера и модель",
            "err_connect_failed": "Не удалось подключиться. Проверь ключ, провайдера и модель.",
            "err_key_rejected": "Ключ не принят. Проверь API-ключ.",
            "err_connect_internet": "Не удалось подключиться. Проверь интернет или провайдера.",
            "err_connection_generic": "ошибка подключения",
            "provider_local_ollama": "Локально: Ollama",
            "provider_hint_key_or_ollama": "Вставь API-ключ или используй локальную Ollama",
            "provider_inferred": "Определено: {label}",
            "provider_openai_compat": "Похоже на OpenAI-compatible ключ",
            "provider_cannot_infer": "Не удалось определить ключ",
            "ollama_models_fetch_failed": "Не удалось получить модели Ollama. Проверь, что Ollama запущена.",
            "models_builtin_list": "Показан встроенный список моделей",
            "models_loaded": "Список моделей загружен",
            "err_enter_key": "✗ Введи API ключ",
            "err_wait_models": "✗ Подожди загрузки списка моделей",
            "err_pick_model": "✗ Выбери модель",
            "model_responds": "✓ Модель «{model}» отвечает",
            "chosen_manual": "Выбран вручную",
        },
        "en": {
            "welcome_subtitle": "Learn to understand code like a pro.",
            "welcome_hint": "For those who write code with AI.",
            "welcome_start": "Start →",
            "api_title": "Connect AI",
            "api_subtitle": "Paste your key — provider will be inferred automatically",
            "picker_provider": "PROVIDER",
            "picker_model": "MODEL",
            "api_key_label": "API KEY",
            "api_key_placeholder": "sk-or-v1-... or AIza... or sk-ant-...",
            "btn_test": "Test connection",
            "btn_finish": "Finish →",
            "btn_back": "← Back",
            "ph_no_provider": "Select a provider first",
            "ph_loading": "Loading models...",
            "ph_no_models": "No models found",
            "ph_ollama_none": "No Ollama models found",
            "default_name": "Student",
            "edit": "Edit",
            "choose": "Choose",
            "connect_in_progress": "Connecting...",
            "connected_ok": "✓ Connected",
            "pick_provider_model_first": "✗ Select a provider and a model first",
            "err_connect_failed": "Couldn't connect. Check your key, provider, and model.",
            "err_key_rejected": "Key rejected. Check your API key.",
            "err_connect_internet": "Couldn't connect. Check your internet connection or provider.",
            "err_connection_generic": "connection error",
            "provider_local_ollama": "Local: Ollama",
            "provider_hint_key_or_ollama": "Paste an API key or use local Ollama",
            "provider_inferred": "Inferred: {label}",
            "provider_openai_compat": "Looks like an OpenAI-compatible key",
            "provider_cannot_infer": "Couldn't infer the key",
            "ollama_models_fetch_failed": "Couldn't fetch Ollama models. Make sure Ollama is running.",
            "models_builtin_list": "Using built-in model list",
            "models_loaded": "Model list loaded",
            "err_enter_key": "✗ Enter an API key",
            "err_wait_models": "✗ Wait for the model list to load",
            "err_pick_model": "✗ Select a model",
            "model_responds": "✓ Model “{model}” responds",
            "chosen_manual": "Chosen manually",
        },
    }

    _W = 860
    _H = 580
    _TITLE_H = 36
    _PROGRESS_H = 46
    _VIEW_H = _H - _TITLE_H - _PROGRESS_H
    _CONTENT_X = 48
    # Welcome + API connection only (other questionnaire screens removed).
    _NUM_SCREENS = 2

    def __init__(self, db=None, config=None, parent=None):
        super().__init__(parent)
        self.db = db
        self.config = config
        self.current_screen = 0
        self._lang = "ru"
        try:
            if self.config:
                self._lang = getattr(self.config.data, "language", "ru") or "ru"
        except Exception:
            self._lang = "ru"
        self._refresh_placeholders()
        self._cards_by_group: dict[str, list[CardWidget]] = {"g1": [], "g2": [], "g3": []}
        self._choice_keys: dict[str, str | None] = {"g1": None, "g2": None, "g3": None}
        self._test_worker: ConnectionTestWorker | None = None
        self._provider_state = ""
        self._manual_provider_mode = False
        self._ollama_no_key = False
        self._ollama_edit_open = False
        self._unknown_manual_open = False
        self._ok_provider_edit_open = False
        self._suspend_api_key_handlers = False
        self._model_worker: ModelLoadWorker | None = None
        self._model_req_id = 0
        self._model_debounce = QTimer(self)
        self._model_debounce.setSingleShot(True)
        self._model_debounce.timeout.connect(self._load_models_for_current_provider)
        self._api_verified = False
        self._spin_timer: QTimer | None = None
        self._spin_frames = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧"]
        self._spin_idx = 0

        self.setWindowFlags(Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFixedSize(self._W, self._H)
        self.setStyleSheet(APP_QSS)

        self._center_on_screen()
        self._build_ui()

    def _t(self, key: str) -> str:
        lang = "en" if str(self._lang).strip().lower() == "en" else "ru"
        return str(self._TEXT.get(lang, {}).get(key) or self._TEXT["ru"].get(key) or key)

    def _refresh_placeholders(self) -> None:
        self._PH_NO_PROVIDER = self._t("ph_no_provider")
        self._PH_LOADING = self._t("ph_loading")
        self._PH_NO_MODELS = self._t("ph_no_models")
        self._PH_OLLAMA_NONE = self._t("ph_ollama_none")

    def _retranslate(self) -> None:
        # Welcome screen
        if hasattr(self, "_welcome_subtitle"):
            self._welcome_subtitle.setText(self._t("welcome_subtitle"))
        if hasattr(self, "_welcome_hint"):
            self._welcome_hint.setText(self._t("welcome_hint"))
        if hasattr(self, "_welcome_start_btn"):
            self._welcome_start_btn.setText(self._t("welcome_start"))
        # API screen
        if hasattr(self, "_api_title"):
            self._api_title.setText(self._t("api_title"))
        if hasattr(self, "_api_subtitle"):
            self._api_subtitle.setText(self._t("api_subtitle"))
        if hasattr(self, "test_btn"):
            self.test_btn.setText(self._t("btn_test"))
        if hasattr(self, "btn_finish"):
            self.btn_finish.setText(self._t("btn_finish"))
        if hasattr(self, "provider_tag_lbl"):
            self.provider_tag_lbl.setText(self._t("picker_provider"))
        if hasattr(self, "prov_action_edit_btn"):
            self.prov_action_edit_btn.setText(self._t("edit"))
        if hasattr(self, "prov_action_choose_btn"):
            self.prov_action_choose_btn.setText(self._t("choose"))

    def _center_on_screen(self) -> None:
        screen = QApplication.primaryScreen()
        if not screen:
            return
        geom = screen.availableGeometry()
        self.move(geom.x() + (geom.width() - self._W) // 2, geom.y() + (geom.height() - self._H) // 2)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setBrush(QColor("#0d0d0d"))
        painter.setPen(QColor("#1a1a1a"))
        painter.drawRoundedRect(self.rect().adjusted(0, 0, -1, -1), 12, 12)

    def _build_ui(self) -> None:
        main = QVBoxLayout(self)
        main.setContentsMargins(0, 0, 0, 0)
        main.setSpacing(0)

        main.addWidget(TitleBar(self))
        main.addWidget(self._create_progress())

        self.viewport = QWidget()
        self.viewport.setFixedSize(self._W, self._VIEW_H)
        self.viewport.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.viewport.setStyleSheet("background: transparent;")
        main.addWidget(self.viewport)

        self.screens_container = QWidget(self.viewport)
        self.screens_container.setFixedSize(self._W * self._NUM_SCREENS, self._VIEW_H)
        self.screens_container.move(0, 0)

        screens_layout = QHBoxLayout(self.screens_container)
        screens_layout.setContentsMargins(0, 0, 0, 0)
        screens_layout.setSpacing(0)
        screens_layout.addWidget(self._create_welcome_screen())
        screens_layout.addWidget(self._create_api_screen())

        self.slide_anim = QPropertyAnimation(self.screens_container, b"pos", self)
        self.slide_anim.setDuration(320)
        self.slide_anim.setEasingCurve(QEasingCurve.Type.OutCubic)

    def _create_progress(self) -> QWidget:
        box = QWidget()
        box.setFixedHeight(self._PROGRESS_H)
        layout = QHBoxLayout(box)
        layout.setContentsMargins(0, 20, 0, 0)
        layout.setSpacing(0)
        layout.setAlignment(Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop)
        self.progress_bar = OnboardingProgressBar(self._NUM_SCREENS)
        layout.addWidget(self.progress_bar)
        return box

    def go_to_screen(self, index: int) -> None:
        index = max(0, min(index, self._NUM_SCREENS - 1))
        if index == self.current_screen:
            return
        self.slide_anim.stop()
        self.slide_anim.setStartValue(self.screens_container.pos())
        self.slide_anim.setEndValue(QPoint(-self._W * index, 0))
        self.slide_anim.start()
        self.progress_bar.set_active(index)
        self.current_screen = index
        if index == 1 and hasattr(self, "api_input"):
            QTimer.singleShot(330, self.api_input.setFocus)

    def _create_screen_base(self) -> tuple[QWidget, QVBoxLayout, QHBoxLayout]:
        screen = QWidget()
        screen.setFixedSize(self._W, self._VIEW_H)
        root = QVBoxLayout(screen)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(self._CONTENT_X, 32, self._CONTENT_X, 0)
        content_layout.setSpacing(0)
        root.addWidget(content, 1)

        nav = QFrame()
        nav.setFixedHeight(68)
        nav.setStyleSheet("border-top: 1px solid #141414; background: transparent;")
        nav_layout = QHBoxLayout(nav)
        nav_layout.setContentsMargins(self._CONTENT_X, 0, self._CONTENT_X, 0)
        nav_layout.setSpacing(0)
        root.addWidget(nav)
        return screen, content_layout, nav_layout

    def _add_titles(self, layout: QVBoxLayout, title: str, subtitle: str) -> None:
        title_lbl = QLabel(title)
        title_lbl.setStyleSheet("color: #e0e0e0; font-size: 22px; font-weight: 650;")
        title_lbl.setFixedHeight(30)
        layout.addWidget(title_lbl)

        sub_lbl = QLabel(subtitle)
        sub_lbl.setStyleSheet("color: #505050; font-size: 13px; font-weight: 450;")
        sub_lbl.setFixedHeight(24)
        layout.addWidget(sub_lbl)
        layout.addSpacing(18)
        return title_lbl, sub_lbl

    def _create_nav_button(self, text: str, primary: bool, callback, disabled: bool = False) -> QPushButton:
        btn = QPushButton(text)
        btn.setObjectName("PrimaryButton" if primary else "BackButton")
        btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        btn.setDisabled(disabled)
        btn.clicked.connect(callback)
        return btn

    def _create_welcome_screen(self) -> QWidget:
        screen, content, nav = self._create_screen_base()

        lbl_reset = (
            " QLabel { background: transparent; border: none; padding: 0; margin: 0; outline: none; }"
        )
        logo = KodyWelcomeWordmark()

        # Ширина поля текста без переноса: QLabel с wordWrap даёт узкий preferred width даже во flex-родителе
        welcome_text_w = self._W - 2 * self._CONTENT_X

        subtitle = QLabel(self._t("welcome_subtitle"))
        self._welcome_subtitle = subtitle
        subtitle.setStyleSheet(
            "color: #b0b0b0; font-size: 17px; font-weight: 600;" + lbl_reset
        )
        subtitle.setWordWrap(False)
        subtitle.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        subtitle.setFixedWidth(welcome_text_w)

        hint = QLabel(self._t("welcome_hint"))
        self._welcome_hint = hint
        hint.setStyleSheet(
            "color: #707070; font-size: 14px; font-weight: 450;" + lbl_reset
        )
        hint.setWordWrap(False)
        hint.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        hint.setFixedWidth(welcome_text_w)

        block = QWidget()
        blk = QVBoxLayout(block)
        blk.setContentsMargins(0, 0, 0, 0)
        blk.setSpacing(0)
        blk.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)
        blk.addWidget(logo, alignment=Qt.AlignmentFlag.AlignLeft)
        blk.addSpacing(14)
        blk.addWidget(subtitle)
        blk.addSpacing(8)
        blk.addWidget(hint)

        # Иначе при addWidget(..., AlignLeft) колонке даётся ширина только логотипа (~160px)
        # и подписи переносятся в 2 строки при пустом месте справа.
        block.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        row = QWidget()
        row_lay = QHBoxLayout(row)
        row_lay.setContentsMargins(0, 0, 0, 0)
        row_lay.setSpacing(0)
        row_lay.addWidget(block, stretch=1)

        content.addStretch(1)
        content.addWidget(row, alignment=Qt.AlignmentFlag.AlignVCenter)
        content.addStretch(1)

        nav.addStretch()
        # Язык приветствия только из config (auto: ru/be/uk или регион RU/BY/UA → ru, иначе en).
        self._welcome_start_btn = self._create_nav_button(self._t("welcome_start"), True, lambda: self.go_to_screen(1))
        nav.addWidget(self._welcome_start_btn)
        return screen

    def _create_name_screen(self) -> QWidget:
        screen, content, nav = self._create_screen_base()
        content.addStretch(1)

        intro = QWidget()
        intro_layout = QVBoxLayout(intro)
        intro_layout.setContentsMargins(0, 0, 0, 0)
        intro_layout.setSpacing(0)

        title = QLabel("Как к тебе обращаться?")
        title.setObjectName("OnboardingNameTitle")
        title.setStyleSheet(
            "QLabel#OnboardingNameTitle { color: #e8e8e8; font-size: 30px; font-weight: 700; "
            "letter-spacing: -0.35px; padding: 0; margin: 0; border: none; background: transparent; }"
        )
        intro_layout.addWidget(title)

        accent_row = QHBoxLayout()
        accent_row.setContentsMargins(0, 6, 0, 0)
        accent = QFrame()
        accent.setObjectName("OnboardingNameAccent")
        accent.setFrameShape(QFrame.Shape.NoFrame)
        accent.setFixedSize(40, 3)
        accent.setStyleSheet(
            "#OnboardingNameAccent { background-color: #007acc; border: none; border-radius: 2px; }"
        )
        accent_row.addWidget(accent)
        accent_row.addStretch(1)
        intro_layout.addLayout(accent_row)

        sub = QLabel(
            "Так Kody будет обращаться к тебе в уроках и в подсказках. "
            "Чтобы перейти дальше, введи имя или ник."
        )
        sub.setWordWrap(True)
        sub.setStyleSheet("color: #636d78; font-size: 14px; font-weight: 450; line-height: 145%; margin-top: 14px;")
        intro_layout.addWidget(sub)

        content.addWidget(intro)
        content.addSpacing(28)

        name_wrap = QFrame()
        name_wrap.setFixedHeight(48)
        name_wrap.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        name_wrap.setStyleSheet(
            "QFrame { background: #141414; border: 1px solid #252525; border-radius: 10px; }"
            "QFrame:hover { border-color: #333942; }"
        )
        inner = QHBoxLayout(name_wrap)
        inner.setContentsMargins(16, 0, 16, 0)
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Например: Дима или Nebula")
        self.name_input.setClearButtonEnabled(True)
        self.name_input.setStyleSheet(
            "background: transparent; border: none; color: #e8e8e8; font-size: 15px;"
        )
        inner.addWidget(self.name_input)
        content.addWidget(name_wrap)

        content.addStretch(1)

        self.name_input.textChanged.connect(self._sync_name_next_btn)

        nav.addWidget(self._create_nav_button("← Назад", False, lambda: self.go_to_screen(0)))
        nav.addStretch()
        self.btn_name_next = self._create_nav_button("Далее →", True, lambda: self.go_to_screen(2), disabled=True)
        nav.addWidget(self.btn_name_next)
        self._sync_name_next_btn()
        return screen

    def _sync_name_next_btn(self) -> None:
        if hasattr(self, "btn_name_next") and hasattr(self, "name_input"):
            self.btn_name_next.setDisabled(not self.name_input.text().strip())

    def _create_card_grid(self, group: str, items: list[tuple[str, str, str]]) -> QGridLayout:
        grid = QGridLayout()
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setHorizontalSpacing(12)
        grid.setVerticalSpacing(12)
        for i, (value_key, text, subtitle) in enumerate(items):
            featured = len(items) == 5 and i == 2
            svg = CHOICE_ICONS[value_key]
            card = CardWidget(svg, text, subtitle, group, value_key, featured=featured)
            card.clicked.connect(lambda c=card: self.select_card(c))
            self._cards_by_group[group].append(card)

            if len(items) == 5:
                # 2 compact cards on top, 1 strong full-width core choice, 2 compact cards below.
                if i < 2:
                    grid.addWidget(card, 0, i)
                elif i == 2:
                    grid.addWidget(card, 1, 0, 1, 2)
                else:
                    grid.addWidget(card, 2, i - 3)
            else:
                grid.addWidget(card, i // 2, i % 2)
        return grid

    def _create_goal_screen(self) -> QWidget:
        screen, content, nav = self._create_screen_base()
        content.addStretch(1)
        self._add_titles(content, "Зачем учишь Python?", "Kody адаптирует примеры под твою цель")
        content.addLayout(
            self._create_card_grid(
                "g1",
                [
                    ("automation", "Автоматизация", "Скрипты, файлы, рутина и быстрые решения"),
                    ("apps", "Приложения", "Интерфейсы, утилиты и свои desktop-проекты"),
                    ("understand_ai", "Понять код от AI", "Главная траектория: разбирать, менять и чинить код нейросетей"),
                    ("bots", "Боты и скрипты", "Telegram, парсеры, API и маленькие помощники"),
                    ("curiosity", "Просто интересно", "Спокойный старт без давления и лишней теории"),
                ],
            )
        )
        content.addStretch(1)
        self.btn_next1 = self._create_nav_button("Далее →", True, lambda: self.go_to_screen(3), True)
        nav.addWidget(self._create_nav_button("← Назад", False, lambda: self.go_to_screen(1)))
        nav.addStretch()
        nav.addWidget(self.btn_next1)
        return screen

    def _create_level_screen(self) -> QWidget:
        screen, content, nav = self._create_screen_base()
        content.addStretch(1)
        self._add_titles(content, "Как работаешь с кодом?", "Честно — Kody подстроится под уровень")
        content.addLayout(
            self._create_card_grid(
                "g2",
                [
                    ("beginner", "Полный новичок", "Почти не писал код сам"),
                    ("vibe_coder", "Копирую из AI", "Запускаю, но не всегда понимаю"),
                    ("intermediate", "Иногда понимаю", "Могу читать простые куски"),
                    ("struggling", "Пишу сам с трудом", "Нужны подсказки и структура"),
                ],
            )
        )
        content.addStretch(1)
        self.btn_next2 = self._create_nav_button("Далее →", True, lambda: self.go_to_screen(4), True)
        nav.addWidget(self._create_nav_button("← Назад", False, lambda: self.go_to_screen(2)))
        nav.addStretch()
        nav.addWidget(self.btn_next2)
        return screen

    def _create_style_screen(self) -> QWidget:
        screen, content, nav = self._create_screen_base()
        content.addStretch(1)
        self._add_titles(content, "Как удобнее учиться?", "Kody подберёт стиль объяснений")
        content.addLayout(
            self._create_card_grid(
                "g3",
                [
                    ("analogies", "Через аналогии", "Сравнения из жизни и простые образы"),
                    ("strict", "Строго", "Точные определения и аккуратные термины"),
                    ("humor", "С юмором", "Легче, живее, без скучной лекции"),
                    ("brief", "Коротко", "Минимум воды, сразу к сути"),
                ],
            )
        )
        content.addStretch(1)
        self.btn_next3 = self._create_nav_button("Далее →", True, lambda: self.go_to_screen(5), True)
        nav.addWidget(self._create_nav_button("← Назад", False, lambda: self.go_to_screen(3)))
        nav.addStretch()
        nav.addWidget(self.btn_next3)
        return screen

    def _create_picker(self, label: str, combo: QComboBox) -> QFrame:
        box = QFrame()
        box.setObjectName("PickerBox")
        box.setFixedHeight(68)
        layout = QVBoxLayout(box)
        layout.setContentsMargins(14, 8, 12, 8)
        layout.setSpacing(2)

        title = QLabel(label)
        title.setObjectName("PickerLabel")
        title.setFixedHeight(16)
        layout.addWidget(title)

        layout.addWidget(combo, 1)
        return box

    def _create_provider_status_box(self) -> QFrame:
        box = QFrame()
        box.setObjectName("ProviderStatusBox")
        box.setFixedHeight(78)
        root = QVBoxLayout(box)
        root.setContentsMargins(14, 8, 14, 8)
        root.setSpacing(4)

        self.provider_tag_lbl = QLabel(self._t("picker_provider"))
        self.provider_tag_lbl.setStyleSheet(
            "color: #606060; font-size: 11px; font-weight: 650; letter-spacing: 0.4px; "
            "background: transparent; border: none; text-transform: uppercase;"
        )
        self.provider_tag_lbl.setFixedHeight(16)
        root.addWidget(self.provider_tag_lbl)

        row = QHBoxLayout()
        row.setSpacing(10)
        row.setContentsMargins(0, 0, 0, 0)

        self.provider_status_value = QLabel("")
        self.provider_status_value.setWordWrap(False)
        self.provider_status_value.setMinimumHeight(28)
        self.provider_status_value.setStyleSheet(
            "color: #d4d4d4; font-size: 13px; font-weight: 500; background: transparent; border: none;"
        )
        self.provider_status_value.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        row.addWidget(self.provider_status_value, 1)

        action_host = QWidget()
        action_host.setFixedWidth(236)
        al = QHBoxLayout(action_host)
        al.setContentsMargins(0, 0, 0, 0)
        al.setSpacing(6)
        al.addStretch(1)

        self.prov_action_ollama_btn = QPushButton("Ollama")
        self.prov_action_ollama_btn.setFixedHeight(28)
        self.prov_action_ollama_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.prov_action_ollama_btn.setStyleSheet(
            "background: transparent; border: none; color: #7aa2c7; font-size: 13px; font-weight: 600; padding: 4px 6px;"
        )
        self.prov_action_ollama_btn.clicked.connect(self._use_ollama_without_key)

        self.prov_action_edit_btn = QPushButton(self._t("edit"))
        self.prov_action_edit_btn.setFixedHeight(28)
        self.prov_action_edit_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.prov_action_edit_btn.setStyleSheet(
            "background: transparent; border: none; color: #7aa2c7; font-size: 13px; font-weight: 600; padding: 4px 6px;"
        )
        self.prov_action_edit_btn.clicked.connect(self._on_provider_edit_clicked)

        self.prov_action_choose_btn = QPushButton(self._t("choose"))
        self.prov_action_choose_btn.setFixedHeight(28)
        self.prov_action_choose_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.prov_action_choose_btn.setStyleSheet(
            "background: transparent; border: none; color: #7aa2c7; font-size: 13px; font-weight: 600; padding: 4px 6px;"
        )
        self.prov_action_choose_btn.clicked.connect(self._open_unknown_manual_provider)

        self.ambiguous_combo = KodyComboBox()
        self.ambiguous_combo.setObjectName("CompactProviderCombo")
        self.ambiguous_combo.setFixedWidth(228)
        for pid in AMBIGUOUS_OAI_PROVIDERS:
            if pid in PROVIDERS:
                self.ambiguous_combo.addItem(PROVIDER_LABELS.get(pid, pid), pid)
        self.ambiguous_combo.currentIndexChanged.connect(self._on_ambiguous_provider_changed)

        self.prov_combo = KodyComboBox()
        self.prov_combo.setObjectName("CompactProviderCombo")
        self.prov_combo.setFixedWidth(228)
        for key in PROVIDER_ORDER:
            if key in PROVIDERS:
                self.prov_combo.addItem(PROVIDER_LABELS.get(key, key), key)
        self.prov_combo.currentIndexChanged.connect(self._on_full_provider_changed)

        al.addWidget(self.prov_action_ollama_btn, 0, Qt.AlignmentFlag.AlignRight)
        al.addWidget(self.prov_action_edit_btn, 0, Qt.AlignmentFlag.AlignRight)
        al.addWidget(self.prov_action_choose_btn, 0, Qt.AlignmentFlag.AlignRight)
        al.addWidget(self.ambiguous_combo, 0, Qt.AlignmentFlag.AlignRight)
        al.addWidget(self.prov_combo, 0, Qt.AlignmentFlag.AlignRight)

        row.addWidget(action_host, 0)
        root.addLayout(row)
        return box

    def _create_api_screen(self) -> QWidget:
        screen, content, nav = self._create_screen_base()
        self._api_title, self._api_subtitle = self._add_titles(content, self._t("api_title"), self._t("api_subtitle"))

        api_box = QFrame()
        api_box.setFixedHeight(68)
        api_box.setStyleSheet("background: #141414; border: 1px solid #222222; border-radius: 10px;")
        api_layout = QVBoxLayout(api_box)
        api_layout.setContentsMargins(14, 8, 10, 8)
        api_layout.setSpacing(2)

        api_label = QLabel(self._t("api_key_label"))
        api_label.setStyleSheet("color: #606060; font-size: 11px; font-weight: 650; letter-spacing: 0.4px; background: transparent; border: none; text-transform: uppercase;")
        api_label.setFixedHeight(16)
        api_layout.addWidget(api_label)

        api_row = QHBoxLayout()
        api_row.setContentsMargins(0, 0, 0, 0)
        api_row.setSpacing(8)
        key_icon = QLabel()
        key_icon.setFixedSize(26, 26)
        key_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        key_icon.setPixmap(svg_to_pixmap(KEY_SLOT_SVG, 22))
        key_icon.setStyleSheet("border: none; background: transparent;")
        api_row.addWidget(key_icon)

        self.api_input = QLineEdit()
        self.api_input.setObjectName("ApiKeyField")
        self.api_input.setPlaceholderText(self._t("api_key_placeholder"))
        self.api_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.api_input.textChanged.connect(self._on_api_key_changed)
        self.eye_action = QAction(create_svg_icon(EYE_CLOSED_SVG), "", self)
        self.eye_action.triggered.connect(self.toggle_password_visibility)
        self.api_input.addAction(self.eye_action, QLineEdit.ActionPosition.TrailingPosition)
        api_row.addWidget(self.api_input, 1)
        api_layout.addLayout(api_row)
        content.addWidget(api_box)
        content.addSpacing(10)

        self.provider_status_box = self._create_provider_status_box()
        content.addWidget(self.provider_status_box)
        content.addSpacing(12)

        self.model_combo = KodyComboBox()
        content.addWidget(self._create_picker(self._t("picker_model"), self.model_combo))
        self.model_combo.currentIndexChanged.connect(self._update_test_button_state)
        self.model_combo.activated.connect(self._reset_api_status)
        content.addSpacing(14)

        self.test_btn = QPushButton(self._t("btn_test"))
        self.test_btn.setObjectName("TestButton")
        self.test_btn.setFixedHeight(44)
        self.test_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.test_btn.clicked.connect(self.run_test)
        content.addWidget(self.test_btn)

        self.status_lbl = QLabel("")
        self.status_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_lbl.setFixedHeight(30)
        self.status_lbl.setStyleSheet("color: #4ec9b0; font-size: 13px; margin-top: 10px;")
        content.addWidget(self.status_lbl)
        content.addStretch()

        self.btn_finish = self._create_nav_button(self._t("btn_finish"), True, self._finish_onboarding, True)
        nav.addWidget(self._create_nav_button(self._t("btn_back"), False, lambda: self.go_to_screen(0)))
        nav.addStretch()
        nav.addWidget(self.btn_finish)

        self._sync_api_provider_ui()
        self._update_test_button_state()
        return screen

    def _hide_provider_actions(self) -> None:
        self.prov_action_ollama_btn.setVisible(False)
        self.prov_action_edit_btn.setVisible(False)
        self.prov_action_choose_btn.setVisible(False)
        self.ambiguous_combo.setVisible(False)
        self.prov_combo.setVisible(False)

    def _set_model_placeholder(self, text: str, disabled: bool = True) -> None:
        self.model_combo.blockSignals(True)
        self.model_combo.clear()
        self.model_combo.addItem(text)
        self.model_combo.blockSignals(False)
        self.model_combo.setDisabled(disabled)
        self._update_test_button_state()

    def _is_real_model_selected(self) -> bool:
        if not self.model_combo.isEnabled():
            return False
        t = self.model_combo.currentText().strip()
        bad = {
            "",
            self._PH_NO_PROVIDER,
            self._PH_LOADING,
            self._PH_NO_MODELS,
            self._PH_OLLAMA_NONE,
        }
        return t not in bad

    def _can_run_connection_test(self) -> bool:
        if self._test_worker and self._test_worker.isRunning():
            return False
        key = self.api_input.text().strip()
        provider = self._effective_provider()
        if provider is None:
            return False
        if not key and provider != "ollama":
            return False
        if not self._is_real_model_selected():
            return False
        return True

    def _update_test_button_state(self) -> None:
        if not hasattr(self, "test_btn"):
            return
        if self._test_worker and self._test_worker.isRunning():
            return
        self.test_btn.setDisabled(not self._can_run_connection_test())

    def _friendly_connection_error(self, msg: str) -> str:
        raw = (msg or "").replace("\n", " ").strip()
        low = raw.lower()
        if "not found" in low:
            return self._t("err_connect_failed")
        if any(
            x in low
            for x in (
                "api key not valid",
                "please pass a valid api key",
                "api_key_invalid",
                "invalid api key",
                "invalid key",
            )
        ):
            return self._t("err_key_rejected")
        if any(
            x in low
            for x in (
                "401",
                "403",
                "unauthorized",
                "incorrect api key",
                "authentication",
            )
        ):
            return self._t("err_key_rejected")
        if any(
            x in low
            for x in (
                "timeout",
                "timed out",
                "connection refused",
                "network is unreachable",
                "errno",
                "getaddrinfo",
            )
        ):
            return self._t("err_connect_internet")
        return raw[:220] if raw else self._t("err_connection_generic")

    def _manual_status_line(self) -> str:
        data = self.prov_combo.currentData()
        pid = data if isinstance(data, str) else ""
        if pid:
            lab = PROVIDER_LABELS.get(pid, pid)
            return f"{self._t('chosen_manual')}: {lab}"
        return self._t("chosen_manual")

    def _refresh_manual_provider_caption(self) -> None:
        if not hasattr(self, "provider_status_value"):
            return
        if self._ok_provider_edit_open or self._unknown_manual_open or self._ollama_edit_open:
            self.provider_status_value.setText(self._manual_status_line())

    def select_card(self, card: CardWidget) -> None:
        group = card.group_name
        for item in self._cards_by_group.get(group, []):
            item.set_selected(item is card)
        self._choice_keys[group] = card.value_key
        if group == "g1":
            self.btn_next1.setDisabled(False)
        elif group == "g2":
            self.btn_next2.setDisabled(False)
        elif group == "g3":
            self.btn_next3.setDisabled(False)

    def _effective_provider(self) -> str | None:
        key = self.api_input.text().strip()
        det, state = resolve_provider_from_key(key)

        if self._ollama_no_key and not key.strip():
            if self._ollama_edit_open:
                data = self.prov_combo.currentData()
                return data if isinstance(data, str) else "ollama"
            return "ollama"

        if state == "no_key":
            return None

        if state == "ok":
            if self._ok_provider_edit_open:
                data = self.prov_combo.currentData()
                return data if isinstance(data, str) else None
            return det

        if state == "ambiguous":
            data = self.ambiguous_combo.currentData()
            return data if isinstance(data, str) else "openai"

        if state == "unknown":
            if self._unknown_manual_open:
                data = self.prov_combo.currentData()
                return data if isinstance(data, str) else None
            return None

        return None

    def _sync_api_provider_ui(self) -> None:
        key = self.api_input.text().strip()
        det, rstate = resolve_provider_from_key(key)
        self._hide_provider_actions()

        self._manual_provider_mode = (
            self._ok_provider_edit_open or self._unknown_manual_open or self._ollama_edit_open
        )

        if self._ollama_no_key and not key:
            self._provider_state = "ollama"
            if self._ollama_edit_open:
                self.prov_combo.setVisible(True)
                self.prov_combo.blockSignals(True)
                ix = self.prov_combo.findData("ollama")
                if ix >= 0:
                    self.prov_combo.setCurrentIndex(ix)
                self.prov_combo.blockSignals(False)
                self.provider_status_value.setText(self._manual_status_line())
                self.provider_status_value.setStyleSheet(
                    "color: #d4d4d4; font-size: 13px; font-weight: 500; background: transparent; border: none;"
                )
            else:
                self.provider_status_value.setText(self._t("provider_local_ollama"))
                self.provider_status_value.setStyleSheet(
                    "color: #7aa2c7; font-size: 13px; font-weight: 500; background: transparent; border: none;"
                )
                self.prov_action_edit_btn.setVisible(True)
            self._apply_models_for_current_provider()
            self._update_test_button_state()
            return

        if rstate == "no_key":
            self._provider_state = "no_key"
            self.provider_status_value.setText(self._t("provider_hint_key_or_ollama"))
            self.provider_status_value.setStyleSheet(
                "color: #d4d4d4; font-size: 13px; font-weight: 500; background: transparent; border: none;"
            )
            self.prov_action_ollama_btn.setVisible(True)
            self._set_model_placeholder(self._PH_NO_PROVIDER, True)
            self._update_test_button_state()
            return

        if rstate == "ok":
            if not det:
                return
            self._provider_state = "manual" if self._ok_provider_edit_open else "ok"
            if self._ok_provider_edit_open:
                self.prov_combo.setVisible(True)
                self.prov_combo.blockSignals(True)
                idx = self.prov_combo.findData(det)
                if idx >= 0:
                    self.prov_combo.setCurrentIndex(idx)
                self.prov_combo.blockSignals(False)
                self.provider_status_value.setText(self._manual_status_line())
                self.provider_status_value.setStyleSheet(
                    "color: #d4d4d4; font-size: 13px; font-weight: 500; background: transparent; border: none;"
                )
            else:
                label = PROVIDER_LABELS.get(det, det)
                self.provider_status_value.setText(self._t("provider_inferred").format(label=label))
                self.provider_status_value.setStyleSheet(
                    "color: #d4d4d4; font-size: 13px; font-weight: 500; background: transparent; border: none;"
                )
                self.prov_action_edit_btn.setVisible(True)
            self._apply_models_for_current_provider()
            self._update_test_button_state()
            return

        if rstate == "ambiguous":
            self._provider_state = "ambiguous"
            self.provider_status_value.setText(self._t("provider_openai_compat"))
            self.provider_status_value.setStyleSheet(
                "color: #d7ba7d; font-size: 13px; font-weight: 500; background: transparent; border: none;"
            )
            self.ambiguous_combo.setVisible(True)
            self._apply_models_for_current_provider()
            self._update_test_button_state()
            return

        if rstate == "unknown":
            if not self._unknown_manual_open:
                self._provider_state = "unknown"
                self.provider_status_value.setText(self._t("provider_cannot_infer"))
                self.provider_status_value.setStyleSheet(
                    "color: #f44747; font-size: 13px; font-weight: 500; background: transparent; border: none;"
                )
                self.prov_action_choose_btn.setVisible(True)
                self._set_model_placeholder(self._PH_NO_PROVIDER, True)
                self._update_test_button_state()
                return
            self._provider_state = "manual"
            self.prov_combo.setVisible(True)
            self.provider_status_value.setText(self._manual_status_line())
            self.provider_status_value.setStyleSheet(
                "color: #d4d4d4; font-size: 13px; font-weight: 500; background: transparent; border: none;"
            )
            self._apply_models_for_current_provider()
            self._update_test_button_state()
            return

    def _apply_models_for_current_provider(self) -> None:
        p = self._effective_provider()
        if p:
            self._populate_models_for_provider(p)
        else:
            self._set_model_placeholder(self._PH_NO_PROVIDER, True)

    def _on_provider_edit_clicked(self) -> None:
        key = self.api_input.text().strip()
        det, state = resolve_provider_from_key(key)
        if self._ollama_no_key and not key.strip():
            self._ollama_edit_open = True
            self.prov_combo.blockSignals(True)
            ix = self.prov_combo.findData("ollama")
            if ix >= 0:
                self.prov_combo.setCurrentIndex(ix)
            self.prov_combo.blockSignals(False)
            self._sync_api_provider_ui()
            return
        if state == "ok" and det:
            self._ok_provider_edit_open = True
            self.prov_combo.blockSignals(True)
            idx = self.prov_combo.findData(det)
            if idx >= 0:
                self.prov_combo.setCurrentIndex(idx)
            self.prov_combo.blockSignals(False)
            self._sync_api_provider_ui()

    def _open_unknown_manual_provider(self) -> None:
        self._unknown_manual_open = True
        self.prov_combo.blockSignals(True)
        ix = self.prov_combo.findData("openrouter")
        if ix >= 0:
            self.prov_combo.setCurrentIndex(ix)
        self.prov_combo.blockSignals(False)
        self._sync_api_provider_ui()

    def _use_ollama_without_key(self) -> None:
        self._suspend_api_key_handlers = True
        self.api_input.blockSignals(True)
        self.api_input.clear()
        self.api_input.blockSignals(False)
        self._suspend_api_key_handlers = False
        self._ollama_no_key = True
        self._ollama_edit_open = False
        self._unknown_manual_open = False
        self._ok_provider_edit_open = False
        self._sync_api_provider_ui()
        self._reset_api_status()
        self._model_debounce.start(300)

    def _on_ambiguous_provider_changed(self, _index: int) -> None:
        self._reset_api_status()
        self._populate_models_for_provider(self._effective_provider() or "openai")

    def _on_full_provider_changed(self, _index: int) -> None:
        self._reset_api_status()
        self._refresh_manual_provider_caption()
        p = self._effective_provider()
        if p:
            self._populate_models_for_provider(p)

    def _on_api_key_changed(self, _text: str) -> None:
        if not self._suspend_api_key_handlers:
            self._ollama_no_key = False
            self._ollama_edit_open = False
        self._unknown_manual_open = False
        self._ok_provider_edit_open = False
        self._sync_api_provider_ui()
        self._reset_api_status()
        self._model_debounce.start(500)

    def _populate_models_for_provider(self, provider_key: str) -> None:
        self.model_combo.clear()
        models = get_fallback_models(provider_key)
        self.model_combo.addItems(models)
        default = get_default_model(provider_key)
        if default:
            idx = self.model_combo.findText(default)
            if idx >= 0:
                self.model_combo.setCurrentIndex(idx)
        self.model_combo.setDisabled(False)
        self._model_debounce.start(300)
        self._update_test_button_state()

    def _set_models_loading(self) -> None:
        self.model_combo.blockSignals(True)
        self.model_combo.clear()
        self.model_combo.addItem(self._PH_LOADING)
        self.model_combo.blockSignals(False)
        self.model_combo.setDisabled(True)
        self._update_test_button_state()

    def _load_models_for_current_provider(self) -> None:
        if not hasattr(self, "model_combo"):
            return
        provider = self._effective_provider()
        if not provider:
            return
        self._model_req_id += 1
        req_id = self._model_req_id
        api_key = self.api_input.text().strip()
        self._set_models_loading()

        worker = ModelLoadWorker(provider, api_key, req_id, self)
        self._model_worker = worker
        worker.models_loaded.connect(self._on_models_loaded)
        worker.finished.connect(worker.deleteLater)
        worker.start()

    def _on_models_loaded(
        self,
        models: list[str],
        source: str,
        live_ok: bool,
        req_id: int,
    ) -> None:
        if req_id != self._model_req_id:
            return
        self._model_worker = None

        pk = self._effective_provider()

        if pk == "ollama" and source in ("fallback_error", "fallback_empty"):
            self._set_model_placeholder(self._PH_OLLAMA_NONE, True)
            self._update_test_button_state()
            if self._api_verified:
                return
            self.status_lbl.setStyleSheet("color: #8b949e; font-size: 13px; margin-top: 10px;")
            self.status_lbl.setText(
                self._t("ollama_models_fetch_failed")
            )
            return

        if not models and pk:
            models = get_fallback_models(pk)

        if not models:
            self._set_model_placeholder(self._PH_NO_MODELS, True)
        else:
            self.model_combo.blockSignals(True)
            self.model_combo.clear()
            self.model_combo.addItems(models)
            self.model_combo.blockSignals(False)
            self.model_combo.setDisabled(False)

            if pk:
                default = get_default_model(pk)
                if default:
                    idx = self.model_combo.findText(default)
                    if idx >= 0:
                        self.model_combo.setCurrentIndex(idx)

        self._update_test_button_state()

        if self._api_verified:
            return

        if source in ("fallback_error", "fallback_empty"):
            self.status_lbl.setStyleSheet("color: #8b949e; font-size: 13px; margin-top: 10px;")
            self.status_lbl.setText(self._t("models_builtin_list"))
        elif live_ok and source == "live":
            self.status_lbl.setStyleSheet("color: #7aa2c7; font-size: 13px; margin-top: 10px;")
            self.status_lbl.setText(self._t("models_loaded"))

    def toggle_password_visibility(self) -> None:
        if self.api_input.echoMode() == QLineEdit.EchoMode.Password:
            self.api_input.setEchoMode(QLineEdit.EchoMode.Normal)
            self.eye_action.setIcon(create_svg_icon(EYE_OPEN_SVG))
        else:
            self.api_input.setEchoMode(QLineEdit.EchoMode.Password)
            self.eye_action.setIcon(create_svg_icon(EYE_CLOSED_SVG))

    def _reset_api_status(self) -> None:
        self._api_verified = False
        self.btn_finish.setDisabled(True)
        self.status_lbl.setText("")
        self.test_btn.setText(self._t("btn_test"))
        self.test_btn.setObjectName("TestButton")
        self.test_btn.setStyleSheet("")
        self.test_btn.style().unpolish(self.test_btn)
        self.test_btn.style().polish(self.test_btn)
        self._update_test_button_state()

    def _start_spinner(self) -> None:
        self._stop_spinner()
        self._spin_idx = 0
        self._spin_timer = QTimer(self)
        self._spin_timer.timeout.connect(self._update_spinner)
        self._spin_timer.start(100)
        self._update_spinner()

    def _stop_spinner(self) -> None:
        if self._spin_timer:
            self._spin_timer.stop()
            self._spin_timer.deleteLater()
            self._spin_timer = None

    def _update_spinner(self) -> None:
        self.test_btn.setText(f"{self._spin_frames[self._spin_idx % len(self._spin_frames)]} {self._t('connect_in_progress')}")
        self._spin_idx += 1

    def run_test(self) -> None:
        key = self.api_input.text().strip()
        provider = self._effective_provider()
        model = self.model_combo.currentText().strip()

        bad_placeholders = {
            self._PH_NO_PROVIDER,
            self._PH_LOADING,
            self._PH_NO_MODELS,
            self._PH_OLLAMA_NONE,
            "Сначала выбери провайдера",
        }

        if provider is None:
            self.status_lbl.setStyleSheet("color: #f44747; font-size: 13px; margin-top: 10px;")
            self.status_lbl.setText(self._t("pick_provider_model_first"))
            return
        if not key and provider != "ollama":
            self.status_lbl.setStyleSheet("color: #f44747; font-size: 13px; margin-top: 10px;")
            self.status_lbl.setText(self._t("err_enter_key"))
            return
        if not self.model_combo.isEnabled():
            self.status_lbl.setStyleSheet("color: #f44747; font-size: 13px; margin-top: 10px;")
            self.status_lbl.setText(self._t("err_wait_models"))
            return
        if model in bad_placeholders:
            self.status_lbl.setStyleSheet("color: #f44747; font-size: 13px; margin-top: 10px;")
            self.status_lbl.setText(
                self._t("err_wait_models")
                if model == self._PH_LOADING
                else self._t("pick_provider_model_first")
            )
            return
        if not model:
            self.status_lbl.setStyleSheet("color: #f44747; font-size: 13px; margin-top: 10px;")
            self.status_lbl.setText(self._t("err_pick_model"))
            return
        if self._test_worker and self._test_worker.isRunning():
            return

        self._api_verified = False
        self.btn_finish.setDisabled(True)
        self.status_lbl.setText("")
        self.test_btn.setDisabled(True)
        self.test_btn.setStyleSheet(
            "background: #141414; border: 1px solid #007acc; border-radius: 8px; color: #007acc; font-size: 14px; font-weight: 500;"
        )
        self._start_spinner()

        cfg = Config(api_key=key, provider=provider, model=model)
        self._test_worker = ConnectionTestWorker(cfg, self)
        self._test_worker.finished_test.connect(self._on_connection_test_finished)
        self._test_worker.start()

    def _on_connection_test_finished(self, ok: bool, msg: str) -> None:
        self._stop_spinner()
        self.test_btn.setDisabled(False)
        worker = self._test_worker
        self._test_worker = None
        if worker:
            worker.deleteLater()

        if ok:
            self._api_verified = True
            self.btn_finish.setDisabled(False)
            self.test_btn.setText(self._t("connected_ok"))
            self.test_btn.setStyleSheet(
                "background: #141414; border: 1px solid #4ec9b0; border-radius: 8px; color: #4ec9b0; font-size: 14px; font-weight: 600;"
            )
            model = self.model_combo.currentText()
            self.status_lbl.setStyleSheet("color: #4ec9b0; font-size: 13px; margin-top: 10px;")
            self.status_lbl.setText(self._t("model_responds").format(model=model))
            self._update_test_button_state()
            return

        self._api_verified = False
        self.btn_finish.setDisabled(True)
        self.test_btn.setText(self._t("btn_test"))
        self.test_btn.setObjectName("TestButton")
        self.test_btn.setStyleSheet("")
        self.test_btn.style().unpolish(self.test_btn)
        self.test_btn.style().polish(self.test_btn)
        short = self._friendly_connection_error(msg or "")
        self.status_lbl.setStyleSheet("color: #f44747; font-size: 13px; margin-top: 10px;")
        self.status_lbl.setText(f"✗ {short}")
        self._update_test_button_state()

    def _finish_onboarding(self) -> None:
        if not self._api_verified:
            return

        # Questionnaire screens removed: use sensible defaults.
        goal_key = "understand_ai"
        level_key = "beginner"
        style_key = "brief"
        display_name = self._t("default_name")
        data = {
            "goal_key": goal_key,
            "level_key": level_key,
            "style_key": style_key,
            "goal": PROFILE_GOALS.get(goal_key, goal_key),
            "level": PROFILE_LEVELS.get(level_key, level_key),
            "style": PROFILE_STYLES.get(style_key, style_key),
            "name": display_name,
            "api_key": self.api_input.text().strip(),
            "provider": self._effective_provider() or "",
            "model": self.model_combo.currentText(),
        }

        if self.db:
            try:
                theme = "dark"
                language = "ru"
                if self.config:
                    theme = getattr(self.config.data, "theme", theme) or theme
                    language = getattr(self.config.data, "language", language) or language

                profile = UserProfile(
                    name=display_name,
                    goal=data["goal"],
                    level=data["level"],
                    style=data["style"],
                    language=language,
                    interests=data["goal"],
                    created_at=datetime.datetime.now().isoformat(),
                )
                self.db.save_profile(profile)
                prev = self.db.get_config()
                cfg = Config(
                    api_key=data["api_key"],
                    provider=data["provider"],
                    model=data["model"],
                    theme=theme,
                    language=language,
                    use_web_main=prev.use_web_main,
                    os_language_seeded=True,
                )
                self.db.save_config(cfg)
                if self.config:
                    self.config.load(self.db)
            except Exception as exc:
                print(f"DB save error: {exc}")

        self.onboarding_complete.emit(data)
        self.close()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setFont(QFont("Segoe UI", 10))
    win = OnboardingWindow()
    win.onboarding_complete.connect(lambda payload: print("Done:", payload))
    win.show()
    sys.exit(app.exec())
