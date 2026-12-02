APP_STYLE = """
QWidget {
    color: #eef3ff;
    font-family: "Segoe UI";
    font-size: 13px;
}
QMainWindow, #Root {
    background: #080e1d;
}
#Sidebar {
    background: #101b32;
    border: 1px solid #293b60;
    border-radius: 22px;
}
#Brand {
    color: #ffffff;
    font-size: 22px;
    font-weight: 800;
}
#Muted {
    color: #a9b8d7;
}
#PageTitle {
    color: #ffffff;
    font-size: 27px;
    font-weight: 800;
}
QLineEdit, QComboBox {
    background: #111d37;
    border: 1px solid #405681;
    border-radius: 12px;
    padding: 10px 12px;
    color: #f3f6ff;
    selection-background-color: #617ed0;
}
QLineEdit:focus, QComboBox:focus {
    border: 1px solid #91a9ff;
}
QComboBox QAbstractItemView {
    background: #172541;
    color: #ffffff;
    selection-background-color: #435c9a;
    border: 1px solid #405681;
}
QPushButton {
    background: #24385f;
    border: 1px solid #3b527e;
    border-radius: 12px;
    padding: 10px 14px;
    color: #f2f5ff;
}
QPushButton:hover {
    background: #304875;
}
QPushButton:pressed {
    background: #1b2b4b;
}
QPushButton#Primary {
    background: #657fe0;
    border: 1px solid #8298f4;
    font-weight: 700;
}
QPushButton#Primary:hover {
    background: #7891ed;
}
QPushButton#Nav {
    text-align: left;
    padding: 13px 14px;
    background: transparent;
    border: 1px solid transparent;
}
QPushButton#Nav:checked {
    background: #2b3d68;
    border: 1px solid #667ebc;
}
QFrame#GlassCard {
    background: #172644;
    border: 1px solid #30466e;
    border-radius: 20px;
}
QFrame#HeroCard {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
        stop:0 #294b83, stop:0.55 #354c83, stop:1 #594c91);
    border: 1px solid #8195d0;
    border-radius: 24px;
}
QLabel#HeroTemp {
    color: white;
    font-size: 49px;
    font-weight: 800;
}
QLabel#HeroIcon {
    font-size: 66px;
}
QListWidget {
    background: #111d37;
    border: 1px solid #30466e;
    border-radius: 14px;
    padding: 8px;
}
QListWidget::item {
    padding: 12px;
    border-radius: 8px;
}
QListWidget::item:selected {
    background: #354c83;
}
QScrollBar:vertical {
    background: #0c1426;
    width: 10px;
    margin: 3px;
}
QScrollBar::handle:vertical {
    background: #405681;
    border-radius: 5px;
    min-height: 24px;
}
QToolTip {
    background: #1a2945;
    color: white;
    border: 1px solid #526b9a;
    padding: 5px;
}
"""
