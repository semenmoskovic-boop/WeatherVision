import sys
from PySide6.QtWidgets import QApplication
from ui.main_window import WeatherVisionWindow
from ui.styles import APP_STYLE


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("WeatherVision")
    app.setStyle("Fusion")
    app.setStyleSheet(APP_STYLE)

    window = WeatherVisionWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
