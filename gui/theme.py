import flet as ft

# Глобальная цепочка цветов нашего комбайна
BG_COLOR = "#0A0E17"         # Глубокий темный хакерский фон
PANEL_BG = "#121824"         # Базовый цвет подложки панелей
PANEL_OPACITY = 0.6          # Прозрачность для эффекта стекла
ACCENT_CYAN = "#00F0FF"      # Ядовитый циан для интерфейса
ACCENT_GREEN = "#00FF66"     # Зеленый для успешных статусов
ERROR_RED = "#FF3366"        # Красный для ошибок
WARNING_YELLOW = "#FFCC00"   # Желтый для предупреждений
TEXT_MAIN = "#E2E8F0"        # Светлый основной текст
TEXT_MUTED = "#64748B"       # Приглушенный серый текст для таймстампов (вернули на место!)

class GhostTheme:
    """Менеджер стилизации интерфейса софта."""
    
    @staticmethod
    def text_style(size=14, color=TEXT_MAIN, bold=False):
        """Генератор унифицированных шрифтов."""
        return ft.TextStyle(
            size=size,
            color=color,
            weight=ft.FontWeight.BOLD if bold else ft.FontWeight.NORMAL,
            font_family="Consolas" # Моноширинный хакерский шрифт
        )

    @staticmethod
    def get_glass_properties():
        """Возвращает базовый набор свойств для эффекта матового стекла (Glassmorphism)."""
        return {
            "bgcolor": ft.colors.with_opacity(PANEL_OPACITY, PANEL_BG),
            "blur": ft.Blur(12, 12), # Стандартное размытие без конфликтов версий
            "border": ft.border.all(1, ft.colors.with_opacity(0.1, ACCENT_CYAN)),
            "border_radius": 12
        }