"""Externe Werte erst am jeweiligen Ausgabeort als Text kodieren."""

from html import escape
import re


def pdf_text(value: object) -> str:
    """Nur selbst erzeugte Zeilenumbrüche als ReportLab-Markup zulassen."""
    text = str(value).replace("\r\n", "\n").replace("\r", "\n")
    return escape(text, quote=False).replace("\n", "<br/>")


def md(value: object) -> str:
    """Zeichenreferenzen erhalten den Text ohne neue Markdown-Strukturelemente."""
    text = str(value)
    return re.sub(
        r"(?i)(?<=www)\.|:(?=\S)|^\d(?=\d{0,8}[.)](?:\s|$))|"
        r"[&<>\\`*_~|\[\]#$@!{}\r\n\t\u2028\u2029]|^[ +.=-]",
        lambda match: f"&#{ord(match[0])};",
        text,
    )
