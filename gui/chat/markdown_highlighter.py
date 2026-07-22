"""
Markdown Syntax Highlighter for PySide6 text controls in code-Buddy.
"""
import re
from PySide6.QtGui import QSyntaxHighlighter, QTextCharFormat, QColor, QFont
from PySide6.QtCore import Qt

class MarkdownSyntaxHighlighter(QSyntaxHighlighter):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.rules = []

        # Headers (# Header)
        header_fmt = QTextCharFormat()
        header_fmt.setForeground(QColor("#A78BFA"))  # Light purple
        header_fmt.setFontWeight(QFont.Bold)
        self.rules.append((re.compile(r"^#+\s.*$"), header_fmt))

        # Bold (**text**)
        bold_fmt = QTextCharFormat()
        bold_fmt.setFontWeight(QFont.Bold)
        bold_fmt.setForeground(QColor("#F3F4F6"))
        self.rules.append((re.compile(r"\*\*.*?\*\*"), bold_fmt))

        # Inline Code (`code`)
        code_fmt = QTextCharFormat()
        code_fmt.setForeground(QColor("#34D399"))  # Mint green
        code_fmt.setBackground(QColor(30, 41, 59, 160))
        code_fmt.setFontFamily("Consolas")
        self.rules.append((re.compile(r"`[^`]+`"), code_fmt))

        # Bullet List Items (* or -)
        list_fmt = QTextCharFormat()
        list_fmt.setForeground(QColor("#F472B6"))
        self.rules.append((re.compile(r"^\s*[\*\-]\s"), list_fmt))

    def highlightBlock(self, text: str):
        for pattern, fmt in self.rules:
            for match in pattern.finditer(text):
                start, end = match.span()
                self.setFormat(start, end - start, fmt)
