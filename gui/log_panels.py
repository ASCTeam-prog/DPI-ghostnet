import flet as ft
from datetime import datetime
# Импортируем наши константы и стили из соседнего модуля темы
from gui.theme import GhostTheme, ACCENT_GREEN, ACCENT_CYAN, TEXT_MUTED, ERROR_RED, WARNING_YELLOW

class LogPanel(ft.Container):
    """
    Компонент терминальной панели логов.
    Автоматически скроллится вниз, фильтрует логи по цветам и держит структуру.
    """
    def __init__(self, max_lines=100, expand=True):
        self.max_lines = max_lines
        
        # Внутренний список Flet, который отвечает за отображение строк
        self.log_list = ft.ListView(
            expand=True,
            spacing=4,
            auto_scroll=True # Включаем аппаратный автоскролл при добавлении новых строк
        )
        
        # Вызываем конструктор родительского контейнера,
        # передавая туда свойства Glassmorphism из нашей темы
        super().__init__(
            padding=15,
            content=self.log_list,
            expand=expand,
            **GhostTheme.get_glass_properties() # Распаковка словаря со стилями стекла
        )

    def add_log(self, message: str, log_type: str = "info"):
        """
        Публичный метод для добавления записей в терминал из любого модуля.
        Доступные типы (log_type): info, success, warning, error
        """
        # Генерируем текущее время в формате ЧЧ:ММ:СС
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        # Цветовая селекция и префиксы под разные типы событий
        if log_type == "success":
            color = ACCENT_GREEN
            prefix = "[+]"
        elif log_type == "warning":
            color = WARNING_YELLOW
            prefix = "[!]"
        elif log_type == "error":
            color = ERROR_RED
            prefix = "[-]"
        else:
            color = ACCENT_CYAN
            prefix = "[*]"

        # Формируем строку лога (Время отдельным цветом, текст отдельным)
        log_entry = ft.Row(
            controls=[
                ft.Text(f"[{timestamp}]", style=GhostTheme.text_style(size=12, color=TEXT_MUTED)),
                ft.Text(f"{prefix} {message}", style=GhostTheme.text_style(size=13, color=color))
            ],
            wrap=True # Если текст лога слишком длинный, он аккуратно перенесется
        )

        # Проверка на переполнение буфера, чтобы приложение не жрало память при долгой работе
        if len(self.log_list.controls) >= self.max_lines:
            self.log_list.controls.pop(0) # Удаляем самый старый лог

        # Добавляем строку в список и принудительно обновляем интерфейс
        self.log_list.controls.append(log_entry)
        self.update()