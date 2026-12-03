import flet as ft
from gui.theme import BG_COLOR
from gui.terminal_page import TerminalPage
from core.cpu_optimizer import CpuOptimizer

async def main(page: ft.Page):
    # 1. Конфигурация окна по стандарту Flet 0.23+
    page.title = "ASC GhostNet DPI Комбайн v1.0.0"
    page.background_color = BG_COLOR
    page.theme_mode = ft.ThemeMode.DARK
    
    page.window.width = 880
    page.window.height = 580
    page.window.resizable = True
    
    page.padding = 15
    page.update() # Убрали await, метод теперь синхронный!

    # 2. Аппаратная изоляция
    CpuOptimizer.isolate_process()

    # 3. Разворачиваем терминал
    terminal = TerminalPage()
    page.add(terminal) # Метод page.add сам внутри вызывает обновление экрана без всяких await
    
    terminal.logger.add_log("=== ASC GHOSTNET DPI УСПЕШНО ИНИЦИАЛИЗИРОВАН ===", "success")
    terminal.logger.add_log("Все бэкенд-модули (WinDivert, Xray, Stresser) привязаны к CLI.", "info")
    terminal.logger.add_log("Система полностью готова к автономной работе. Введите 'help' в консоль.", "info")
    page.update()

if __name__ == "__main__":
    ft.app(target=main)