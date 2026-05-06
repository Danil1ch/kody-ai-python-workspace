from __future__ import annotations

import re

from PyQt6.QtCore import QRegularExpression
from PyQt6.QtGui import QColor, QFont, QSyntaxHighlighter, QTextCharFormat


class PythonHighlighter(QSyntaxHighlighter):
    """Minimal Python подсветка в духе VS Code (тёмная тема)."""

    _KEYWORDS = [
        "def",
        "class",
        "if",
        "else",
        "elif",
        "for",
        "while",
        "return",
        "import",
        "from",
        "as",
        "with",
        "try",
        "except",
        "finally",
        "raise",
        "pass",
        "break",
        "continue",
        "lambda",
        "yield",
        "True",
        "False",
        "None",
        "and",
        "or",
        "not",
        "in",
        "is",
    ]
    _BUILTINS = {
        "print",
        "len",
        "range",
        "type",
        "input",
        "int",
        "str",
        "float",
        "list",
        "dict",
        "tuple",
        "set",
    }

    def __init__(self, document) -> None:  # type: ignore[no-untyped-def]
        super().__init__(document)
        self._rules: list[tuple[QRegularExpression, QTextCharFormat]] = []
        self._build_rules()

    def _fmt(self, color: str, bold: bool = False) -> QTextCharFormat:
        f = QTextCharFormat()
        f.setForeground(QColor(color))
        if bold:
            f.setFontWeight(QFont.Weight.Bold)
        return f

    def _build_rules(self) -> None:
        kw = self._fmt("#569cd6", True)
        for w in self._KEYWORDS:
            pat = r"\b" + re.escape(w) + r"\b"
            self._rules.append((QRegularExpression(pat), kw))

        string_fmt = self._fmt("#ce9178")
        self._rules.append((QRegularExpression(r"(['\"])((?:\\.|(?!\1).)*)\1"), string_fmt))
        self._rules.append(
            (QRegularExpression(r'("""|\'\'\')((?:\\.|(?!\1).)*)\1'), string_fmt)
        )

        self._rules.append((QRegularExpression(r"#[^\n]*"), self._fmt("#6a9955")))
        self._rules.append((QRegularExpression(r"\b[0-9]+\.?[0-9]*\b"), self._fmt("#b5cea8")))

        builtin = self._fmt("#4ec9b0")
        for b in sorted(self._BUILTINS):
            self._rules.append((QRegularExpression(rf"\b{b}\b"), builtin))

    def highlightBlock(self, text: str) -> None:  # type: ignore[override]
        for rx, fmt in self._rules:
            it = rx.globalMatch(text)
            while it.hasNext():
                m = it.next()
                self.setFormat(m.capturedStart(), m.capturedLength(), fmt)
