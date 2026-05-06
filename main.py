import sys
from pathlib import Path

from PyQt6.QtCore import QTimer
from PyQt6.QtWidgets import QApplication

from app.data_paths import migrate_legacy_app_data_from_project_root
from app.logging_setup import setup_application_logging
from app.platform_ui_language import apply_os_default_language_if_needed
from app.storage.config import AppConfig
from app.storage.database import Database
from app.ui.app_icon import apply_icon_to_application
from app.ui.onboarding import OnboardingWindow
from app.ui.themes import apply_theme
from app.ui.web_main_window import WEB_MAIN_AVAILABLE, WebMainWindow


def _needs_onboarding(profile, cfg: AppConfig) -> bool:
    if profile is None:
        return True
    if cfg.data.provider.strip().lower() == "ollama":
        return False
    return not cfg.data.api_key.strip()


def _dist_index_path() -> Path:
    return Path(__file__).resolve().parent / "app" / "web" / "dist" / "index.html"


def _open_main_window(db: Database, config: AppConfig):
    """
    WebMainWindow (если доступен); иначе ошибка окружения.
    """
    web_build_ready = WEB_MAIN_AVAILABLE and _dist_index_path().is_file()
    if web_build_ready:
        try:
            win = WebMainWindow(db, config)
            win.show()
            return win
        except Exception:
            pass
    raise RuntimeError("Web main unavailable (no dist or QtWebEngine).")


def main() -> None:
    setup_application_logging()

    project_root = Path(__file__).resolve().parent
    migrate_legacy_app_data_from_project_root(project_root)

    app = QApplication(sys.argv)
    app.setApplicationName("Kody")
    apply_icon_to_application()

    db = Database()
    db.create_tables()

    config = AppConfig()
    config.load(db)

    profile = db.get_profile()
    if _needs_onboarding(profile, config):
        apply_os_default_language_if_needed(db)
        config.load(db)

    apply_theme(app, config.data.theme)
    # VS Code-подобная тёмная база поверх assets/styles (не ломает светлую тему)
    if config.data.theme.strip().lower() != "light":
        try:
            import qtvscodestyle as qvs

            base = qvs.load_stylesheet(qvs.Theme.DARK_VS)
            app.setStyleSheet(base + "\n" + app.styleSheet())
        except ImportError:
            pass

    _opened: list[object] = []

    if _needs_onboarding(profile, config):

        ob = OnboardingWindow(db, config)

        def launch_main() -> None:
            win = _open_main_window(db, config)
            _opened.append(win)

        ob.onboarding_complete.connect(lambda data: QTimer.singleShot(0, launch_main))
        ob.show()
        _opened.append(ob)
    else:
        window = _open_main_window(db, config)
        _opened.append(window)

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
