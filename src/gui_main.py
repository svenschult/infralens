import sys
from contextlib import nullcontext

from automation.dependency_checker import startup_imports


with startup_imports("PySide6", "reportlab") if __name__ == "__main__" else nullcontext():
    from pathlib import Path
    from PySide6.QtWidgets import QApplication, QMessageBox

    from config.config import ConfigError

    from gui.main_window import MainWindow


def main():

    app = QApplication.instance() or QApplication(sys.argv)

    app.setApplicationName("InfraLens")
    app.setApplicationVersion("1.0.0-dev.1")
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

    try:
        window = MainWindow()
    except ConfigError as error:
        QMessageBox.critical(None, "InfraLens – Start abgebrochen", str(error))
        return 2
    window.show()

    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
