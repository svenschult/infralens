"""Eigenständige A4-Inventarliste für eine bereits getroffene Auswahl."""

from datetime import date
from io import BytesIO

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import LongTable, Paragraph, SimpleDocTemplate, TableStyle

from reporting.assignment import ReportAssignment
from reporting.output_text import pdf_text


def _owner(assignment, confirmed, without_customer):
    if assignment is None and without_customer is True and confirmed is False:
        return "Ohne Auftraggeber"
    if isinstance(assignment, ReportAssignment) and confirmed is True and without_customer is False:
        return f"Kunden-ID: {assignment.customer_id}   |   Auftrag: {assignment.reference}"
    raise ValueError("Auftrag bestätigen oder ausdrücklich ohne Auftraggeber ausgeben.")


def render_inventory_pdf(selected, *, assignment: ReportAssignment | None = None,
                         confirmed=False, without_customer=False,
                         filtered=False, include_services=False) -> bytes:
    """Der Aufrufer bestätigt die Zuordnung der gesamten Auswahl vor dem Aufruf."""
    owner = _owner(assignment, confirmed, without_customer)
    if not isinstance(selected, (list, tuple)) or not all(isinstance(row, dict) for row in selected):
        raise ValueError("Eine Inventarliste auswählen.")
    if not selected:
        raise ValueError("Keine Filtertreffer." if filtered else "Das Inventar ist leer.")

    today = date.today().strftime("%d.%m.%Y")
    scope = "Gefilterte Auswahl" if filtered else "Auswahl"
    navy = colors.HexColor("#17334B")
    teal = colors.HexColor("#086D70")
    body = ParagraphStyle("Zelle", fontName="Helvetica", fontSize=9, leading=12)
    header = ParagraphStyle("Spalten", parent=body, fontName="Helvetica-Bold",
                            textColor=colors.white)
    labels = ["Gerät", "IP / Hostblock", "OS-Hinweis", "Vermutete Rolle"]
    widths = [0.28, 0.23, 0.25, 0.24]
    if include_services is True:
        labels.append("Dienste")
        widths = [0.22, 0.20, 0.20, 0.20, 0.18]

    rows = [[Paragraph(label, header) for label in labels]]
    for asset in selected:
        values = [asset.get("hostname"), asset.get("host_id") or asset.get("ip"),
                  asset.get("os"), ", ".join(asset.get("roles", []))]
        if include_services is True:
            values.append("\n".join(
                f"{item.get('port', '')} {item.get('service', '')}".strip()
                for item in asset.get("services", [])
            ))
        rows.append([Paragraph(pdf_text(value or "Keine Angabe"), body) for value in values])

    def page(canvas, doc):
        left, right = doc.leftMargin, A4[0] - doc.rightMargin
        canvas.saveState()
        canvas.setFillColor(colors.white)
        canvas.rect(0, 0, *A4, fill=1, stroke=0)
        canvas.setFillColor(teal)
        canvas.setFont("Helvetica-Bold", 10)
        canvas.drawString(left, A4[1] - 46, "InfraLens")
        canvas.setFillColor(navy)
        canvas.setFont("Helvetica-Bold", 19)
        canvas.drawString(left, A4[1] - 72, "Geräteinventar")
        canvas.setFont("Helvetica", 9)
        canvas.drawRightString(right, A4[1] - 70, f"{scope}   |   Hostblöcke: {len(rows) - 1}")
        canvas.drawString(left, A4[1] - 92, owner)
        canvas.drawRightString(right, A4[1] - 92, today)
        canvas.setStrokeColor(teal)
        canvas.line(left, 48, right, 48)
        canvas.drawString(left, 32, "Vertraulich   |   Angaben aus dem ausgewählten Inventar")
        canvas.drawRightString(right, 32, f"Seite {doc.page}")
        canvas.restoreState()

    stream = BytesIO()
    doc = SimpleDocTemplate(stream, pagesize=A4, title="InfraLens Geräteinventar",
                            leftMargin=15 * mm, rightMargin=15 * mm, topMargin=102, bottomMargin=56)
    table = LongTable(rows, colWidths=[(doc.width - 12) * w for w in widths],
                      repeatRows=1, splitInRow=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), navy),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#EDF4F6")]),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    doc.build([table], onFirstPage=page, onLaterPages=page)
    return stream.getvalue()
