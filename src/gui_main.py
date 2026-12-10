
import sys

from pathlib import Path
from PySide6.QtWidgets import QApplication

from gui.main_window import MainWindow


def main():

    app = QApplication(sys.argv)

    app.setApplicationName("InfraLens")
    app.setApplicationVersion("1.0.0-dev")
    app.setOrganizationName("InfraLens")
    app.setStyle("Fusion")

    stylesheet_path = (
        Path(__file__).resolve().parent
        / "gui"
        / "styles"
        / "dark.qss"
    )

    if stylesheet_path.exists():

        app.setStyleSheet(
            stylesheet_path.read_text(encoding="utf-8-sig")
        )

    window = MainWindow()
    window.show()

    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
