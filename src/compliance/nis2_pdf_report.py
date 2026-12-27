from reporting.output_text import pdf_text
from security.analyzer import EVIDENCE_NOTE
import os
from matplotlib.figure import Figure

from reporting.report_charts import render_chart

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    Image,
    PageBreak
)


def create_risk_chart(nis2_statistics):
    labels = []
    sizes = []

    for category, data in nis2_statistics.items():
        if data["count"] > 0:
            labels.append(category)
            sizes.append(data["percentage"])

    if not sizes:
        labels = ["Keine Zuordnungen"]
        sizes = [100]

    figure = Figure(figsize=(6, 6))
    axes = figure.subplots()
    axes.pie(
        sizes,
        labels=labels,
        textprops={"parse_math": False, "usetex": False},
        autopct="%1.1f%%",
        startangle=90,
        wedgeprops={"width": 0.4}
    )
    axes.set_title("Verteilung der NIS2-Zuordnungen")
    return render_chart(figure)


def create_nis2_pdf_report(
    nis2_mapping,
    nis2_statistics,
    target_info,
    output_path,
    *,
    report_label: str = "",
    import_limit: str | None = None,
):
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()
    story = []

    story.append(Paragraph("InfraLens NIS2 Security Overview Report", styles["Title"]))
    story.append(Spacer(1, 12))

    if report_label:
        story.append(Paragraph(pdf_text(report_label), styles["BodyText"]))
    if import_limit:
        story.append(Paragraph(pdf_text(import_limit), styles["BodyText"]))
    story.append(Paragraph("Executive Summary", styles["Heading2"]))
    story.append(Paragraph(
        pdf_text(EVIDENCE_NOTE + " Die Zuordnungen dienen der Orientierung. "
        "Ihre Anteile sind kein Erfüllungsgrad und keine Zertifizierung."),
        styles["BodyText"]
    ))
    story.append(Spacer(1, 16))

    story.append(Paragraph("Einzelhostansicht – erster Host im Prüfumfang", styles["Heading2"]))

    target_data = [
        ["Hostname", target_info.get("hostname", "Unbekannt")],
        ["IP-Adresse", target_info.get("host_id", target_info.get("ip", "Unbekannt"))],
        ["OS-Hinweis", target_info.get("os", "Unbekannt")],
        ["MAC/Hersteller", target_info.get("mac", "Unbekannt")]
    ]

    target_data = [[key, Paragraph(pdf_text(value), styles["BodyText"])] for key, value in target_data]
    target_table = Table(target_data, colWidths=[120, 350], splitInRow=1)
    target_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.lightgrey),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("PADDING", (0, 0), (-1, -1), 6),
    ]))

    story.append(target_table)
    story.append(Spacer(1, 16))

    story.append(Paragraph("Statistische Übersicht", styles["Heading2"]))

    chart_data = create_risk_chart(nis2_statistics)
    story.append(Image(chart_data, width=320, height=320))
    story.append(Spacer(1, 16))

    stats_data = [["NIS2-Kategorie", "Anzahl", "Anteil"]]

    for category, data in nis2_statistics.items():
        stats_data.append([
            Paragraph(pdf_text(category), styles["BodyText"]),
            str(data["count"]),
            f"{data['percentage']} %"
        ])

    stats_table = Table(stats_data, colWidths=[260, 80, 80], splitInRow=1)
    stats_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 6),
    ]))

    story.append(stats_table)
    story.append(PageBreak())

    story.append(Paragraph("NIS2-orientiertes Mapping aller Hosts im Prüfumfang", styles["Heading2"]))

    for category, items in nis2_mapping.items():
        story.append(Paragraph(pdf_text(category), styles["Heading3"]))

        if items:
            for item in items:
                story.append(Paragraph(pdf_text(f"- {item}"), styles["BodyText"]))
        else:
            story.append(Paragraph(
                "- Keine Zuordnung aus den vorliegenden Daten. Die Erfüllung bleibt offen.",
                styles["BodyText"]
            ))

        story.append(Spacer(1, 10))

    story.append(PageBreak())

    story.append(Paragraph("Priorisierte Empfehlungen", styles["Heading2"]))

    recommendations = [
        "Hinweise mit hoher Priorität fachlich prüfen.",
        "Zugriffskontrollen und administrative Zugänge überprüfen.",
        "Nicht benötigte Dienste deaktivieren.",
        "Netzwerksegmentierung bewerten.",
        "Monitoring und Incident-Response-Prozesse prüfen.",
        "Backups und Wiederherstellungsprozesse dokumentieren.",
        "Regelmäßige Scans und Vorher/Nachher-Vergleiche durchführen."
    ]

    for recommendation in recommendations:
        story.append(Paragraph(pdf_text(f"- {recommendation}"), styles["BodyText"]))

    story.append(Spacer(1, 16))

    story.append(Paragraph("Hinweis", styles["Heading2"]))
    story.append(Paragraph(
        "Dieser Bericht ist eine technische, NIS2-orientierte Einschätzung. "
        "Er stellt keine Rechtsberatung und keine vollständige Compliance-Prüfung dar.",
        styles["BodyText"]
    ))

    doc.build(story)
