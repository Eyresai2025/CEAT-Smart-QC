"""Shared CEAT PyQt6 colour tokens and base styling."""
from dataclasses import dataclass

@dataclass(frozen=True)
class ApolloTheme:
    PURPLE: str = "#003B71"
    PURPLE_2: str = "#B8460A"
    PURPLE_3: str = "#064C8C"
    DEEP: str = "#09285A"
    DEEP_2: str = "#003B71"
    BG: str = "#F1F5F9"
    PANEL: str = "#FFFFFF"
    TEXT: str = "#172033"
    TEXT_2: str = "#334155"
    MUTED: str = "#64748B"
    MUTED_2: str = "#94A3B8"
    LINE: str = "#E2E8F0"
    SOFT: str = "#F8FAFC"
    SOFT_PURPLE: str = "#EFF6FF"
    SUCCESS: str = "#169B50"
    DANGER: str = "#DC3545"
    WARNING: str = "#D97706"

    @classmethod
    def app_stylesheet(cls) -> str:
        return f"""
        QToolTip {{
            background: {cls.PANEL}; color: {cls.TEXT};
            border: 1px solid {cls.LINE}; padding: 5px 8px;
        }}
        """
