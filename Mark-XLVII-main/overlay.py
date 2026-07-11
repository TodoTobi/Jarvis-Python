import ctypes
import math
import platform

from PyQt6.QtCore import Qt, QPointF, QTimer, pyqtSignal
from PyQt6.QtGui import QColor, QPainter, QPen, QRadialGradient
from PyQt6.QtWidgets import QApplication, QWidget


class MiniOverlay(QWidget):
    restore_requested = pyqtSignal()

    STATE_COLORS = {
        "SPEAKING":   ("#ff6b00", "#cc4400"),
        "LISTENING":  ("#00ff88", "#009955"),
        "THINKING":   ("#ffcc00", "#cc9900"),
        "PROCESSING": ("#ffcc00", "#cc9900"),
        "MUTED":      ("#ff3366", "#cc0033"),
        "SLEEPING":   ("#007a99", "#004d66"),
    }
    DEFAULT_COLOR = ("#00d4ff", "#007a99")

    def __init__(self, main_window=None):
        super().__init__()
        self._main_window = main_window
        self._state = "LISTENING"
        self._tick = 0
        self._pulse = 1.0
        self._base_pos = None
        self._drag_pos = None
        self._drag_start = None
        self._dragging = False
        self._our_hwnd = None
        self._game_mode = False

        self.setWindowTitle("JARVIS Mini")
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
            | Qt.WindowType.WindowDoesNotAcceptFocus
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        self.setFixedSize(160, 160)

        screen = QApplication.primaryScreen().availableGeometry()
        self.move(screen.width() - 180, screen.height() - 180)
        self._base_pos = self.pos()

        self._tmr = QTimer(self)
        self._tmr.timeout.connect(self._step)
        self._tmr.start(16)

        self._game_tmr = QTimer(self)
        self._game_tmr.timeout.connect(self._check_game_fullscreen)
        self._game_tmr.start(2000)

    def set_state(self, state: str):
        self._state = state

    def _step(self):
        self._tick += 1
        t = self._tick * 0.05

        if self._state == "SPEAKING":
            pulse = 1.0 + 0.10 * math.sin(t * 5.0)
        elif self._state in ("THINKING", "PROCESSING"):
            pulse = 1.0 + 0.05 * math.sin(t * 3.0)
        elif self._state == "LISTENING":
            pulse = 1.0 + 0.03 * math.sin(t * 2.0)
        elif self._state == "MUTED":
            pulse = 1.0 + 0.01 * math.sin(t * 0.5)
        else:
            pulse = 1.0 + 0.02 * math.sin(t)

        self._pulse = pulse

        if self._base_pos and not self._dragging:
            fx = 8 * math.sin(t * 0.3)
            fy = 4 * math.sin(t * 0.2 + 1.0)
            self.move(
                int(self._base_pos.x() + fx),
                int(self._base_pos.y() + fy),
            )

        self.update()

    def _check_game_fullscreen(self):
        if platform.system() != "Windows":
            return
        try:
            user32 = ctypes.windll.user32
            hwnd = user32.GetForegroundWindow()
            if hwnd == 0:
                return

            if self._our_hwnd is None:
                self._our_hwnd = int(self.winId())

            if hwnd == self._our_hwnd:
                if self._game_mode:
                    self._game_mode = False
                    self.show()
                return

            rect = ctypes.wintypes.RECT()
            user32.GetWindowRect(hwnd, ctypes.byref(rect))
            screen_w = user32.GetSystemMetrics(0)
            screen_h = user32.GetSystemMetrics(1)

            w = rect.right - rect.left
            h = rect.bottom - rect.top
            is_fs = w >= screen_w and h >= screen_h

            desktop_hwnd = user32.GetDesktopWindow()
            shell_hwnd = user32.GetShellWindow()

            if is_fs and hwnd not in (desktop_hwnd, shell_hwnd):
                self._game_mode = True
                self.hide()
            else:
                self._game_mode = False
                if not self.isVisible() and self._main_window and not self._main_window.isVisible():
                    self.show()
        except Exception:
            pass

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        cw, ch = self.width(), self.height()
        cx, cy = cw / 2, ch / 2
        base_r = 48 * self._pulse

        colors = self.STATE_COLORS.get(self._state, self.DEFAULT_COLOR)
        main_color = QColor(colors[0])
        dark_color = QColor(colors[1])

        for i in range(6, 0, -1):
            r = base_r + i * 14
            c = QColor(main_color)
            c.setAlpha(max(0, 28 - i * 4))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(c)
            painter.drawEllipse(QPointF(cx, cy), r, r)

        gradient = QRadialGradient(QPointF(cx, cy), base_r)
        gradient.setColorAt(0.0, QColor("#ffffff"))
        gradient.setColorAt(0.25, main_color)
        gradient.setColorAt(0.7, dark_color)
        gradient.setColorAt(1.0, QColor(dark_color).darker(130))

        painter.setBrush(gradient)
        painter.setPen(QPen(QColor(main_color).darker(120), 1.5))
        painter.drawEllipse(QPointF(cx, cy), base_r, base_r)

        hx = cx - base_r * 0.3
        hy = cy - base_r * 0.3
        highlight = QRadialGradient(QPointF(hx, hy), base_r * 0.55)
        highlight.setColorAt(0.0, QColor(255, 255, 255, 140))
        highlight.setColorAt(0.4, QColor(255, 255, 255, 30))
        highlight.setColorAt(1.0, QColor(255, 255, 255, 0))
        painter.setBrush(highlight)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(QPointF(cx, cy), base_r, base_r)

        if self._state != "SLEEPING":
            dot_color = {
                "LISTENING": QColor("#00ff88"),
                "SPEAKING": QColor("#ff6b00"),
                "THINKING": QColor("#ffcc00"),
                "MUTED": QColor("#ff3366"),
            }.get(self._state, QColor("#00d4ff"))
            painter.setBrush(dot_color)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawEllipse(QPointF(cx, cy + base_r - 6), 4, 4)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_pos = event.globalPosition().toPoint()
            self._drag_start = self.pos()
            self._dragging = False

    def mouseMoveEvent(self, event):
        if self._drag_pos is None:
            return
        delta = event.globalPosition().toPoint() - self._drag_pos
        if delta.manhattanLength() > 5:
            self._dragging = True
            self.move(self._drag_start + delta)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            if not self._dragging:
                self.restore_requested.emit()
            self._base_pos = self.pos()
            self._drag_pos = None
            self._dragging = False

    def closeEvent(self, event):
        if self._main_window:
            self._main_window.close()
        event.accept()
