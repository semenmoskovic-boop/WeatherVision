from PySide6.QtCore import Qt
from PySide6.QtGui import QPainter, QPen, QFont
from PySide6.QtWidgets import QFrame, QVBoxLayout, QLabel, QWidget


def make_card(title, value, subtitle, icon=""):
    card = QFrame()
    card.setObjectName("GlassCard")
    layout = QVBoxLayout(card)
    layout.setContentsMargins(18, 14, 18, 14)
    layout.setSpacing(6)

    top = QLabel(f"{title}  {icon}".strip())
    top.setStyleSheet("color:#aebddd; font-size:11px;")
    number = QLabel(value)
    number.setStyleSheet("font-size:27px; font-weight:800; color:#ffffff;")
    note = QLabel(subtitle)
    note.setObjectName("Muted")

    layout.addWidget(top)
    layout.addWidget(number)
    layout.addWidget(note)
    return card, number, note


class TemperatureChart(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.labels = []
        self.values = []
        self.setMinimumHeight(125)

    def set_data(self, labels, values):
        self.labels = list(labels)
        self.values = [float(v) for v in values if v is not None]
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        rect = self.rect().adjusted(18, 14, -18, -22)

        if len(self.values) < 2:
            painter.setPen(Qt.gray)
            painter.drawText(rect, Qt.AlignCenter,
                             "Почасовой прогноз появится после загрузки данных")
            return

        low = min(self.values) - 2
        high = max(self.values) + 2
        span = max(high - low, 1)
        points = []
        count = len(self.values)

        for i, value in enumerate(self.values):
            x = rect.left() + i * rect.width() / (count - 1)
            y = rect.bottom() - (value - low) / span * (rect.height() - 24)
            points.append((int(x), int(y)))

        pen = QPen(Qt.GlobalColor.cyan, 3)
        painter.setPen(pen)
        for first, second in zip(points, points[1:]):
            painter.drawLine(first[0], first[1], second[0], second[1])

        painter.setPen(QPen(Qt.GlobalColor.white, 2))
        painter.setFont(QFont("Segoe UI", 9))
        for index, (x, y) in enumerate(points):
            painter.drawEllipse(x - 3, y - 3, 6, 6)
            if index < len(self.labels):
                painter.drawText(x - 22, rect.bottom() + 17, 44, 18,
                                 Qt.AlignCenter, self.labels[index])
            if index % 2 == 0:
                painter.drawText(x - 20, y - 22, 40, 16,
                                 Qt.AlignCenter, f"{self.values[index]:.0f}°")
