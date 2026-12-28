from reporting.output_text import pdf_text
from security.analyzer import EVIDENCE_NOTE
import os
from datetime import datetime

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
    KeepTogether,
    Image
)

from reporting.report_charts import (
    create_risk_distribution_chart,
    create_asset_role_chart,
    create_os_distribution_chart
)


def create_security_pdf_report(
    output_path,
    target_info,
    asset_inventory,
    action_plan,
    scan_context,
    management_intelligence,
    executive_actions
):
    # Zielordner erstellen
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    # PDF vorbereiten
    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()

    normal = styles["BodyText"]
    normal.wordWrap = "CJK"

    small = ParagraphStyle(
        "Small",
        parent=styles["BodyText"],
        fontSize=8,
        leading=10,
        wordWrap="CJK"
    )

    score_style = ParagraphStyle(
        "ScoreStyle",
        parent=styles["Title"],
        fontSize=28,
        leading=34,
        alignment=1
    )

    story = []
    now = datetime.now().strftime("%d.%m.%Y %H:%M")

    # Deckblatt
    logo_path = os.path.join("assets", "logo", "infralens_logo.png")

    if os.path.exists(logo_path):
        logo = Image(logo_path, width=280, height=173)
        logo.hAlign = "CENTER"
        story.append(logo)

    story.append(Spacer(1, 20))
    story.append(Paragraph("InfraLens Security Assessment", styles["Title"]))
    story.append(Spacer(1, 20))
    story.append(Paragraph("Infrastructure & Security Analysis Report", styles["Heading2"]))
    story.append(Spacer(1, 20))
    if "report_label" in scan_context:
        story.append(Paragraph(pdf_text(scan_context["report_label"]), normal))
    story.append(Paragraph(f"Erstellt am: {now}", normal))
    story.append(Spacer(1, 10))
    story.append(Paragraph("Vertrauliches Dokument", normal))
    story.append(Spacer(1, 200))
    story.append(Paragraph("Erstellt mit InfraLens", normal))
    story.append(PageBreak())

    # Management Summary
    story.append(Paragraph("1. Management Summary", styles["Heading2"]))
    story.append(Spacer(1, 10))

    score = management_intelligence.get("score")
    level = management_intelligence.get("level", "Unbekannt")
    summary = management_intelligence.get("summary", "")

    story.append(Paragraph("InfraLens Security Index", styles["Heading2"]))
    score_label = f"{score} / 100" if score is not None else "Nicht bewertbar"
    story.append(Paragraph(pdf_text(score_label), score_style))
    story.append(Paragraph(pdf_text(f"Indexklasse: {level}"), styles["Heading3"]))
    story.append(Spacer(1, 12))
    if score is not None:
        story.append(Paragraph(create_score_bar(score), normal))
    story.append(Spacer(1, 16))
    story.append(Paragraph(pdf_text(summary), normal))
    story.append(Spacer(1, 20))

    story.append(Paragraph(EVIDENCE_NOTE, normal))
    story.append(PageBreak())

    # Executive Action Center
    story.append(Paragraph("2. Executive Action Center", styles["Heading2"]))
    story.append(Spacer(1, 10))

    action_intro = "Vorschläge nach heuristischer Priorität. Die Voraussetzungen sind vor Änderungen zu prüfen."
    story.append(Paragraph(action_intro, normal))
    story.append(Spacer(1, 16))

    if executive_actions:
        for index, action in enumerate(executive_actions, start=1):
            action_block = []

            title = (
                f"{index}. {action.get('priority', 'Unbekannt')} - "
                f"{action.get('title', 'Keine Maßnahme')}"
            )

            action_block.append(Paragraph(pdf_text(title), styles["Heading3"]))

            action_data = [
                [
                    Paragraph("Gerät", small),
                    Paragraph(
                        pdf_text(f"{action.get('device', 'Unbekannt')} "
                        f"({action.get('host_id', action.get('ip', 'Unbekannt'))})"),
                        small
                    )
                ],
                [
                    Paragraph("Status", small),
                    Paragraph(pdf_text(action.get("status", "Offen")), small)
                ],
                [
                    Paragraph("Grund", small),
                    Paragraph(pdf_text(action.get("reason", "Keine Begründung")), small)
                ]
            ]

            action_table = Table(action_data, colWidths=[140, 330], splitInRow=1)
            action_table.setStyle(default_table_style())

            action_block.append(action_table)
            action_block.append(Spacer(1, 14))

            story.append(KeepTogether(action_block))
    else:
        story.append(Paragraph("Keine priorisierten Executive Actions erkannt.", normal))

    story.append(PageBreak())

    # Management Dashboard
    story.append(Paragraph("3. Management Dashboard", styles["Heading2"]))
    story.append(Spacer(1, 10))

    risk_chart_data = create_risk_distribution_chart(asset_inventory)
    role_chart_data = create_asset_role_chart(asset_inventory)
    os_chart_data = create_os_distribution_chart(asset_inventory)

    story.append(Paragraph("Risikoverteilung", styles["Heading3"]))
    risk_chart = Image(risk_chart_data, width=300, height=300)
    risk_chart.hAlign = "CENTER"
    story.append(risk_chart)

    story.append(Spacer(1, 18))

    story.append(Paragraph("Vermutete Rollen", styles["Heading3"]))
    role_chart = Image(role_chart_data, width=430, height=250)
    role_chart.hAlign = "CENTER"
    story.append(role_chart)

    story.append(PageBreak())

    story.append(Paragraph("Betriebssystem-Verteilung", styles["Heading3"]))
    os_chart = Image(os_chart_data, width=430, height=250)
    os_chart.hAlign = "CENTER"
    story.append(os_chart)

    story.append(Spacer(1, 20))

    # Top Abzüge
    story.append(Paragraph("Wichtigste Gründe für Punktabzug", styles["Heading3"]))

    deductions = management_intelligence.get("deductions", [])

    if deductions:
        deduction_data = [
            [
                Paragraph("Kategorie", small),
                Paragraph("Punkte", small),
                Paragraph("Begründung", small)
            ]
        ]

        for deduction in deductions[:8]:
            deduction_data.append([
                Paragraph(pdf_text(deduction.get("category", "Unbekannt")), small),
                Paragraph(pdf_text(f"-{deduction.get('points', 0)}"), small),
                Paragraph(pdf_text(deduction.get("reason", "Keine Begründung")), small)
            ])

        deduction_table = Table(deduction_data, colWidths=[110, 60, 300], repeatRows=1, splitInRow=1)
        deduction_table.setStyle(header_table_style())
        story.append(deduction_table)
    elif score is None:
        story.append(Paragraph("Ohne Bewertung sind keine Abzüge bestimmbar.", normal))
    else:
        story.append(Paragraph("Keine relevanten Punktabzüge erkannt.", normal))

    story.append(PageBreak())

    # Executive Summary
    story.append(Paragraph("4. Executive Summary", styles["Heading2"]))

    summary_text = (
        "Dieser Bericht fasst die wichtigsten Ergebnisse der Infrastruktur- "
        "und Security-Analyse zusammen. Der Fokus liegt auf erfassten Hostblöcken, "
        "Hypothesen und vorgeschlagenen Maßnahmen."
    )

    story.append(Paragraph(summary_text, normal))
    story.append(Spacer(1, 12))

    # Scan-Kontext
    story.append(Paragraph("5. Scan-Kontext", styles["Heading2"]))

    scan_context_data = [
        [
            Paragraph("Prüfgerät / Scan-System", small),
            Paragraph(pdf_text(scan_context.get("scanner_ip", "Unbekannt")), small)
        ],
        [
            Paragraph("Rolle", small),
            Paragraph(pdf_text(scan_context.get("scanner_role", "Unbekannt")), small)
        ],
        [
            Paragraph("Hinweis", small),
            Paragraph(pdf_text(scan_context.get("note", "Keine Hinweise")), small)
        ]
    ]

    scan_context_table = Table(scan_context_data, colWidths=[150, 320], splitInRow=1)
    scan_context_table.setStyle(default_table_style())

    story.append(scan_context_table)
    story.append(Spacer(1, 20))

    # Zielsystem
    story.append(Paragraph("6. Einzelhostansicht – erster Host im Prüfumfang", styles["Heading2"]))

    target_data = [
        [Paragraph("Primärer Host", small), Paragraph(pdf_text(target_info.get("host_id", target_info.get("ip", "Unbekannt"))), small)],
        [Paragraph("Hostname", small), Paragraph(pdf_text(target_info.get("hostname", "Unbekannt")), small)],
        [Paragraph("OS-Hinweis", small), Paragraph(pdf_text(target_info.get("os", "Unbekannt")), small)],
        [Paragraph("MAC / Hersteller", small), Paragraph(pdf_text(target_info.get("mac", "Unbekannt")), small)]
    ]

    target_table = Table(target_data, colWidths=[130, 330], splitInRow=1)
    target_table.setStyle(default_table_style())

    story.append(target_table)
    story.append(Spacer(1, 20))

    # Risikoübersicht
    story.append(Paragraph("7. Risikoübersicht", styles["Heading2"]))

    risk_count = count_asset_risks(asset_inventory)

    risk_data = [
        [Paragraph("Risikostufe", small), Paragraph("Hostblöcke", small)],
        [Paragraph("Critical", small), Paragraph(str(risk_count["Critical"]), small)],
        [Paragraph("High", small), Paragraph(str(risk_count["High"]), small)],
        [Paragraph("Medium", small), Paragraph(str(risk_count["Medium"]), small)],
        [Paragraph("Low", small), Paragraph(str(risk_count["Low"]), small)],
        [Paragraph("Nicht bewertet", small), Paragraph(str(risk_count["Nicht bewertet"]), small)]
    ]

    risk_table = Table(risk_data, colWidths=[220, 120], splitInRow=1)
    risk_table.setStyle(header_table_style())

    story.append(risk_table)
    story.append(Spacer(1, 20))

    # Maßnahmenplan
    story.append(Paragraph("8. Priorisierter Maßnahmenplan", styles["Heading2"]))

    if action_plan:
        action_data = [
            [
                Paragraph("Priorität", small),
                Paragraph("Gerät", small),
                Paragraph("Maßnahme", small),
                Paragraph("Status", small)
            ]
        ]

        for action in action_plan:
            device = (
                f"{action.get('hostname', 'Unbekannt')} "
                f"({action.get('host_id', action.get('ip', 'Unbekannt'))})"
            )

            action_data.append([
                Paragraph(pdf_text(action.get("priority", "Unbekannt")), small),
                Paragraph(pdf_text(device), small),
                Paragraph(pdf_text(action.get("title", "Keine Maßnahme")), small),
                Paragraph(pdf_text(action.get("status", "Offen")), small)
            ])

        action_table = Table(action_data, colWidths=[60, 120, 260, 50], repeatRows=1, splitInRow=1)
        action_table.setStyle(header_table_style())
        story.append(action_table)
    else:
        story.append(Paragraph("Keine priorisierten Maßnahmen erkannt.", normal))

    story.append(PageBreak())

    # Geräte-Inventarliste
    story.append(Paragraph("9. Inventar nach Hostblock", styles["Heading2"]))
    story.append(Spacer(1, 8))

    if asset_inventory:
        for asset in asset_inventory:
            asset_block = []

            title = (
                f"{asset.get('host_id', asset.get('ip', 'Unbekannt'))} "
                f"- Heuristische Einstufung: {asset.get('risk', 'Unbekannt')}"
            )

            asset_block.append(Paragraph(pdf_text(title), styles["Heading3"]))

            roles = ", ".join(asset.get("roles", []))
            if not roles:
                roles = "Unbekannt"

            asset_data = [
                [Paragraph("Hostname", small), Paragraph(pdf_text(asset.get("hostname", "Unbekannt")), small)],
                [Paragraph("OS-Hinweis", small), Paragraph(pdf_text(asset.get("os", "Unbekannt")), small)],
                [Paragraph("MAC / Hersteller", small), Paragraph(pdf_text(asset.get("mac", "Unbekannt")), small)],
                [Paragraph("Vermutete Rollen", small), Paragraph(pdf_text(roles), small)]
            ]

            asset_table = Table(asset_data, colWidths=[120, 350], splitInRow=1)
            asset_table.setStyle(default_table_style())

            asset_block.append(asset_table)
            asset_block.append(Spacer(1, 8))
            for limit in dict.fromkeys(service["evidence_limit"] for service in asset["services"]):
                asset_block.append(Paragraph(pdf_text(limit), small))
            asset_block.append(Paragraph("Gründe für die Einstufung:", normal))

            for reason in asset.get("risk_reasons", []):
                asset_block.append(Paragraph(pdf_text(f"- {reason}"), small))

            asset_block.append(Spacer(1, 6))
            asset_block.append(Paragraph("Empfohlene Maßnahmen:", normal))

            for recommendation in asset.get("recommendations", []):
                asset_block.append(Paragraph(pdf_text(f"- {recommendation}"), small))

            asset_block.append(Spacer(1, 12))

            story.append(KeepTogether(asset_block))
    else:
        story.append(Paragraph("Keine Hostblöcke erfasst.", normal))

    story.append(PageBreak())

    # Hinweis
    story.append(Paragraph("Hinweis", styles["Heading2"]))

    note = (
        "Dieser Bericht dient der technischen Orientierung und Dokumentation "
        "in einer kontrollierten oder autorisierten Umgebung. Er ersetzt keine "
        "vollständige rechtliche oder organisatorische Sicherheitsprüfung."
    )

    story.append(Paragraph(note, normal))

    # PDF schreiben
    doc.build(story)

def create_score_bar(score):
    filled_blocks = int(score / 10)
    empty_blocks = 10 - filled_blocks

    return "█" * filled_blocks + "░" * empty_blocks


def count_asset_risks(asset_inventory):
    risk_count = {
        "Critical": 0,
        "High": 0,
        "Medium": 0,
        "Low": 0,
        "Nicht bewertet": 0
    }

    for asset in asset_inventory:
        risk = asset.get("risk", "Low")

        if risk in risk_count:
            risk_count[risk] += 1

    return risk_count


def default_table_style():
    return TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.lightgrey),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 6),
        ("VALIGN", (0, 0), (-1, -1), "TOP")
    ])


def header_table_style():
    return TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 5),
        ("VALIGN", (0, 0), (-1, -1), "TOP")
    ])
