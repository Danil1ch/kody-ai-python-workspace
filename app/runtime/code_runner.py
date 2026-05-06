from __future__ import annotations

import ast
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


class CodeRunner:
    """Sandboxed subprocess execution with import allowlist."""

    FORBIDDEN_IMPORTS: set[str] = {
        "os",
        "subprocess",
        "shutil",
        "sys",
        "socket",
        "requests",
        "urllib",
        "http",
        "ftplib",
        "smtplib",
    }

    @classmethod
    def check_safety(cls, code: str) -> tuple[bool, str]:
        """Parse AST and forbid imports of risky top-level modules."""
        try:
            tree = ast.parse(code)
        except SyntaxError as e:
            return False, f"Синтаксическая ошибка: {e}"

        forbidden = cls.FORBIDDEN_IMPORTS
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    base = alias.name.split(".")[0]
                    if base in forbidden:
                        return False, f"Запрещённый импорт: {base}"
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    base = node.module.split(".")[0]
                    if base in forbidden:
                        return False, f"Запрещённый импорт: {base}"
        return True, ""

    @classmethod
    def run(cls, code: str, stdin_text: str | None = None) -> dict[str, object]:
        """Run ``code`` in a temp folder; optional ``stdin_text`` forwarded to stdin."""
        ok, err = cls.check_safety(code)
        if not ok:
            return {
                "success": False,
                "stdout": "",
                "stderr": f"⚠️ {err}",
                "timeout": False,
            }

        td = tempfile.mkdtemp(prefix="kody_run_")
        try:
            p = Path(td) / "temp_file.py"
            p.write_text(code, encoding="utf-8")

            stdin_kw: dict[str, object] = {}
            if stdin_text is not None:
                stdin_kw["input"] = stdin_text

            proc = subprocess.run(
                [sys.executable, "-u", str(p)],
                cwd=td,
                capture_output=True,
                text=True,
                timeout=5,
                **stdin_kw,
            )
            stdout = proc.stdout or ""
            stderr = proc.stderr or ""
            return {
                "success": proc.returncode == 0,
                "stdout": stdout,
                "stderr": stderr,
                "timeout": False,
            }
        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "stdout": "",
                "stderr": "⏱️ Похоже код зациклился (timeout 5с)",
                "timeout": True,
            }
        except Exception:
            return {
                "success": False,
                "stdout": "",
                "stderr": "⚠️ Не удалось выполнить код.",
                "timeout": False,
            }
        finally:
            shutil.rmtree(td, ignore_errors=True)

