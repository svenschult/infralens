"""Nur nach bestätigtem Systemdialog Seiten aus der Vorschau ausgeben."""

from PySide6.QtCore import QRect, Qt
from PySide6.QtGui import QPainter
from PySide6.QtPrintSupport import QPrinter


def print_inventory(document, printer, validate):
    count = document.pageCount()
    if (not printer.isValid() or printer.outputFileName()
            or printer.outputFormat() != QPrinter.OutputFormat.NativeFormat):
        raise ValueError("Kein gültiges Druckgerät.")
    if printer.printRange() == QPrinter.PrintRange.AllPages:
        pages = list(range(count))
    elif printer.printRange() == QPrinter.PrintRange.PageRange:
        ranges = printer.pageRanges()
        if ranges.isEmpty() or ranges.lastPage() > count:
            raise ValueError("Ungültiger Seitenbereich.")
        pages = [i for i in range(count) if ranges.contains(i + 1)]
    else:
        raise ValueError("Nicht unterstützte Seitenauswahl.")
    if not pages:
        raise ValueError("Keine Seiten ausgewählt.")
    if printer.pageOrder() == QPrinter.PageOrder.LastPageFirst:
        pages.reverse()

    painter = QPainter()
    validate()
    if not painter.begin(printer):
        raise OSError("Druckstart fehlgeschlagen.")
    try:
        area = painter.viewport()
        for index, page in enumerate(pages):
            if index and not printer.newPage():
                raise OSError("Seitenwechsel fehlgeschlagen.")
            size = document.pagePointSize(page).toSize()
            size.scale(area.size(), Qt.AspectRatioMode.KeepAspectRatio)
            target = QRect(0, 0, size.width(), size.height())
            target.moveCenter(area.center())
            # Speicherbedarf für die Rasterung auf ungefähr 300 dpi bei A4 begrenzen.
            if size.height() > 3508:
                size.scale(2480, 3508, Qt.AspectRatioMode.KeepAspectRatio)
            image = document.render(page, size)
            if image.isNull():
                raise OSError("Seite nicht lesbar.")
            painter.drawImage(target, image)
    except BaseException:
        printer.abort()
        raise
    finally:
        ended = painter.end()
    if not ended:
        raise OSError("Druckabschluss nicht bestätigt.")
