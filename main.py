"""Ponto de entrada do Shipping Sweet Spot Optimizer."""
import sys

from PySide6.QtWidgets import QApplication

from gui.main_window import MainWindow


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("Shipping Sweet Spot Optimizer")
    app.setStyle("Fusion")  # tema claro nativo em todos os sistemas
    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
