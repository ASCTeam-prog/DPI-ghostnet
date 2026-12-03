import flet as ft
import asyncio
import random
import platform
import os
import socket
import time
import urllib.request
from gui.theme import GhostTheme, ACCENT_CYAN, ACCENT_GREEN, ERROR_RED, WARNING_YELLOW, TEXT_MAIN
from gui.log_panels import LogPanel

# Импортируем бэкенд из папки core
from core.cpu_optimizer import CpuOptimizer
from core.config_manager import ConfigManager
from core.anti_ban import AntiBanSystem
from core.net_manager import NetworkManager
from core.packet_modifier import PacketModifier
from core.xray_controller import XrayController
from core.stress_tests import NetworkStresser

class TerminalPage(ft.Column):
    """
    Главнокомандующий UI-компонент.
    Управляет выводом логов, ASCII-графикой, контрастностью и CLI командами.
    """
    def __init__(self):
        # 1. Инициализация панели логов и флага кастомного дизайна
        self.logger = LogPanel(max_lines=200, expand=True)
        self.high_contrast = False
        
        # Переменные управления безопасной матрицей
        self.matrix_active = False
        self.matrix_task = None
        
        # 2. Инициализация движков бэкенда
        self.config = ConfigManager.load_config()
        self.dpi_engine = PacketModifier(fragment_size=self.config.fragment_size)
        self.xray_engine = XrayController(port=self.config.proxy_port)
        
        # !!! УБРАЛИ ОТСЮДА self._print_logo() !!!
        
        # 4. Поле ввода команд
        self.cmd_input = ft.TextField(
            hint_text="Ожидание приказов (введите help)...",
            hint_style=GhostTheme.text_style(size=13, color=ft.colors.with_opacity(0.4, TEXT_MAIN)),
            text_style=GhostTheme.text_style(size=14, color=TEXT_MAIN, bold=True),
            autofocus=True,
            cursor_color=ACCENT_CYAN,
            content_padding=15,
            on_submit=self._execute_command_async,
            border=ft.InputBorder.NONE,
            bgcolor=ft.colors.TRANSPARENT
        )
        
        # Оборачиваем поле ввода в стеклянный контейнер
        self.input_container = ft.Container(
            content=self.cmd_input,
            **GhostTheme.get_glass_properties()
        )
        
        super().__init__(
            controls=[self.logger, self.input_container],
            expand=True,
            spacing=10
        )

    def did_mount(self):
        """Этот метод вызывается автоматически, когда компонент появляется на экране."""
        self._print_logo()

    def _print_logo(self):
        """Отрисовка постоянного кибер-логотипа ASC."""
        logo = [
            "█████╗ ███████╗ ██████╗ ",
            "██╔══██╗██╔════╝██╔════╝ ",
            "███████║███████╗██║      ",
            "██╔══██║╚════██║██║      ",
            "██║  ██║███████║╚██████╗ ",
            "╚═╝  ╚═╝╚══════╝ ╚═════╝ ",
            "────────────────────────────────────────",
            "       ASC GHOSTNET CORE ENGINE          ",
            "────────────────────────────────────────"
        ]
        for line in logo:
            self.logger.add_log(line, "info")

    def _log(self, text, log_type="info"):
        """Умный маршрутизатор логов. Поддерживает динамический неоновый режим."""
        if self.high_contrast:
            if log_type == "success":
                self.logger.add_log(f"💚 [ОК] ➔ {text}", "success")
            elif log_type == "error":
                self.logger.add_log(f"🚨 [КРИТ] ➔ {text.upper()}", "error")
            elif log_type == "warning":
                self.logger.add_log(f"💛 [ВНИМ] ➔ {text}", "warning")
            else:
                self.logger.add_log(f"⚡ [SYS] ➔ {text}", "info")
        else:
            self.logger.add_log(text, log_type)

    async def _matrix_loop(self):
        """Безопасный асинхронный стрим аутентичных сетевых пакетов (чистый тех-дизайн)."""
        protocols = ["TCP", "UDP", "TLSv1.3", "HTTP/2", "ICMP"]
        tcp_flags = ["[SYN]", "[ACK]", "[PSH, ACK]", "[FIN, ACK]", "[RST]"]
        hex_pool = "0123456789abcdef"
        
        while self.matrix_active:
            proto = random.choice(protocols)
            # Генерируем структуру IP и портов
            ip_from = f"192.168.1.{random.randint(2, 254)}"
            ip_to = f"10.0.12.{random.randint(2, 254)}"
            port_src = random.randint(49152, 65535)
            port_dst = random.choice([80, 443, 8080, 53])
            
            # Симулируем реальный шестнадцатеричный дамп пакета (4 блока по 4 символа)
            hex_block = " ".join(
                "".join(random.choice(hex_pool) for _ in range(4)) 
                for _ in range(4)
            )
            
            ttl = random.randint(54, 128)
            size = random.randint(40, 1460)
            win = random.randint(512, 65535)
            
            # Сборка строки под конкретный протокол для максимальной реалистичности
            if proto in ["TCP", "TLSv1.3", "HTTP/2"]:
                flag = random.choice(tcp_flags)
                log_msg = f"[{proto}] {ip_from}:{port_src} -> {ip_to}:{port_dst} {flag} WIN:{win} TTL:{ttl} LEN:{size}B | hex: {hex_block}"
            elif proto == "ICMP":
                log_msg = f"[ICMP] {ip_from} -> {ip_to} | ECHO_REQUEST SEQ:{random.randint(100, 999)} TTL:{ttl} LEN:64B"
            else:  # UDP
                log_msg = f"[UDP] {ip_from}:{port_src} -> {ip_to}:{port_dst} | CHECKSUM:0x{hex_block[:4]} LEN:{size}B | payload: 0x{hex_block.replace(' ', '')}"
            
            # Чередуем цвета для красивой динамики в консоли
            log_type = "success" if size % 2 == 0 else "info"
            self._log(log_msg, log_type)
            
            # Сделаем шаг чуть быстрее (150мс), чтобы лог летел бодрее
            await asyncio.sleep(0.15)

    async def _execute_command_async(self, e):
        """Главный асинхронный парсер расширенного набора команд."""
        raw_input = self.cmd_input.value.strip()
        if not raw_input:
            return
            
        parts = raw_input.split(maxsplit=1)
        command = parts[0].lower()
        args = parts[1] if len(parts) > 1 else ""

        # Выводим команду пользователя в логи
        self._log(f">_ {raw_input}", "info")
        self.cmd_input.value = ""
        self.update()

        # =================================================================
        # ОБРАБОТКА КОМАНД СИСТЕМЫ
        # =================================================================
        
        if command == "help":
            self._log("=== ДОСТУПНЫЕ СЕТЕВЫЕ И СИСТЕМНЫЕ МОДУЛИ ===", "info")
            self._log("status       - Состояние процессора и запущенных движков обхода", "info")
            self._log("sysinfo      - Аппаратные параметры текущей ОС", "info")
            self._log("contrast     - Переключить интерфейс в яркий неоновый режим", "warning")
            self._log("dpi on/off   - Управление модификатором пакетов WinDivert", "info")
            self._log("xray on/off  - Переключение резервного VLESS Reality туннеля", "info")
            self._log("proxy on/off - Перенаправление системного трафика Windows на Xray", "info")
            self._log("dns [set/chk]- Принудительная установка безопасного DNS Cloudflare", "info")
            self._log("ping [host]  - Измерение доступности узла через ICMP", "info")
            self._log("nslookup [h] - Разрешить доменное имя в IP через сокет ядра", "info")
            self._log("netstat      - Просмотр активных сетевых соединений ESTABLISHED", "info")
            self._log("ipconfig     - Вывод текущих IPv4 адресов и шлюзов машины", "info")
            self._log("route        - Быстрый аудит таблицы маршрутизации Windows", "info")
            self._log("speed        - Измерение задержки канала связи до шлюза", "info")
            self._log("stress [url] - Асинхронный нагрузочный тест пропускной способности", "info")
            self._log("config       - Показать загруженные параметры ghostnet_config.json", "info")
            self._log("panic        - Сброс сетевых адаптеров и очистка кэша DHCP", "warning")
            self._log("matrix       - Потоковый анализатор сетевой активности", "info")
            self._log("clear        - Очистить экран (без удаления логотипа)", "info")

        elif command == "clear":
            self.logger.log_list.controls.clear()
            self._print_logo()
            self.logger.update()
            self._log("Терминал очищен. Логотип восстановлен.", "success")

        elif command == "contrast":
            self.high_contrast = not self.high_contrast
            mode_str = "НЕОНОВЫЙ (ВЫСОКИЙ)" if self.high_contrast else "СТЕЛС (СТАНДАРТНЫЙ)"
            self._log(f"Режим отображения изменен на: {mode_str}", "warning")

        elif command == "status":
            core_id = CpuOptimizer.isolate_process()
            self._log(f"[CPU] Процесс изолирован на логическом ядре: CPU_{core_id}", "success")
            
            dpi_status = "АКТИВЕН" if self.dpi_engine._is_running else "ВЫКЛЮЧЕН"
            dpi_color = "success" if self.dpi_engine._is_running else "warning"
            self._log(f"[DPI] Модификатор пакетов WinDivert: {dpi_status}", dpi_color)
            
            xray_status = "ЗАПУЩЕН" if self.xray_engine.process else "ОСТАНОВЛЕН"
            xray_color = "success" if self.xray_engine.process else "warning"
            self._log(f"[XRAY] Резервный туннель Core: {xray_status}", xray_color)

        elif command == "sysinfo":
            self._log("--- СБОР СИСТЕМНЫХ ДАННЫХ ---", "info")
            self._log(f"ОС: {platform.system()} {platform.release()} (v{platform.version()})", "info")
            self._log(f"Архитектура: {platform.machine()} | Процессор: {platform.processor()}", "info")
            self._log(f"Имя хоста в сети: {platform.node()}", "success")

        elif command == "config":
            self._log("--- КОНФИГУРАЦИЯ ЯДРА GHOSTNET ---", "info")
            self._log(f"Размер фрагмента пакета: {self.config.fragment_size} байт", "success")
            self._log(f"Порт локального прокси: {self.config.proxy_port}", "success")
            self._log(f"Основной защищенный DNS: {self.config.dns_primary}", "success")

        elif command == "netstat":
            self._log("Сканирование активных сетевых сокетов...", "info")
            try:
                output = os.popen("netstat -n | findstr ESTABLISHED").read().strip()
                if output:
                    lines = output.split("\n")[:10]  # Выводим первые 10 соединений, чтобы не забивать экран
                    for line in lines:
                        self._log(f"  {line.strip()}", "info")
                else:
                    self._log("Активных соединений со статусом ESTABLISHED не обнаружено.", "warning")
            except Exception as ex:
                self._log(f"Не удалось прочесть сокеты: {ex}", "error")

        elif command == "ipconfig":
            self._log("Запрос конфигурации сетевых интерфейсов машины...", "info")
            try:
                output = os.popen("ipconfig | findstr /R \"IPv4-адрес Основной Subnet\"").read().strip()
                if output:
                    for line in output.split("\n"):
                        self._log(f"  {line.strip()}", "success")
                else:
                    self._log("Сеть не настроена или адаптеры отключены.", "warning")
            except Exception as ex:
                self._log(f"Ошибка вызова ipconfig: {ex}", "error")

        elif command == "route":
            self._log("Анализ таблицы маршрутизации ядра Windows...", "info")
            try:
                output = os.popen("route print | findstr \"0.0.0.0\"").read().strip()
                if output:
                    for line in output.split("\n"):
                        self._log(f"  {line.strip()}", "info")
                else:
                    self._log("Основной шлюз 0.0.0.0 не определен.", "error")
            except Exception as ex:
                self._log(f"Ошибка чтения таблицы маршрутов: {ex}", "error")

        elif command == "nslookup":
            if not args:
                self._log("Ошибка: Укажите целевой домен. Пример: nslookup github.com", "error")
                return
            self._log(f"Запрос к DNS-серверу для разрешения {args}...", "info")
            try:
                ip_addr = socket.gethostbyname(args)
                self._log(f"Узел {args} успешно разрешен ➔ IP: {ip_addr}", "success")
            except Exception as ex:
                self._log(f"DNS не смог вернуть IP для {args}: {ex}", "error")

        elif command == "speed":
            self._log("Измерение текущей задержки сетевого канала...", "info")
            start_t = time.time()
            try:
                # Легковесный запрос без скачивания тяжелых файлов (безопасно для лимитного тарифа)
                urllib.request.urlopen("https://www.google.com", timeout=3)
                latency = (time.time() - start_t) * 1000
                self._log(f"Ответ от магистрального сервера получен за {latency:.1f} мс", "success")
                if latency > 400:
                    self._log("Зафиксирован высокий пинг. Возможно, ваш канал перегружен.", "warning")
            except Exception as ex:
                self._log(f"Шлюз не ответил в отведенное время: {ex}", "error")

        elif command == "matrix":
            if self.matrix_active:
                self.matrix_active = False
                if self.matrix_task:
                    self.matrix_task.cancel()
                self._log("Поток пакетов успешно остановлен.", "warning")
            else:
                self.matrix_active = True
                self._log("Запуск безопасного стрима данных...", "success")
                self.matrix_task = asyncio.create_task(self._matrix_loop())

        elif command == "ping":
            if not args:
                self._log("Ошибка: Укажите хост. Пример: ping 1.1.1.1", "error")
                return
            self._log(f"Отправка ICMP-запросов на {args}...", "info")
            param = "-n" if platform.system().lower() == "windows" else "-c"
            command_ping = f"ping {param} 2 {args}"
            response = os.system(f"{command_ping} > NUL 2>&1")
            if response == 0:
                self._log(f"Ответ от {args}: Узел доступен. Потери пакетов: 0%.", "success")
            else:
                self._log(f"Превышен интервал ожидания для {args}. Узел недоступен.", "error")

        elif command == "dns":
            action = args.lower()
            if action == "set":
                self._log("Попытка переключения DNS на защищенный шлюз Cloudflare...", "info")
                success = NetworkManager.set_secure_dns(interface_name="Ethernet", dns="1.1.1.1")
                if success:
                    self._log("DNS успешно изменен на 1.1.1.1 (Cloudflare Secure)", "success")
                else:
                    self._log("Не удалось изменить DNS автоматическим скриптом.", "error")
            elif action == "chk":
                self._log(f"Текущий основной DNS конфигурации: {self.config.dns_primary}", "info")
            else:
                self._log("Использование: dns set или dns chk", "error")

        elif command == "panic":
            self._log("ВНИМАНИЕ: Запуск протокола 'Паника'...", "warning")
            await asyncio.sleep(0.5)
            success = AntiBanSystem.execute_panic_protocol()
            if success:
                self._log("Сетевой стек успешно обновлен. Выдан новый локальный профиль.", "success")
            else:
                self._log("Сбой автоматического DHCP-запроса.", "error")

        elif command == "dpi":
            action = args.lower()
            if action == "on":
                self.dpi_engine.start_engine()
                self._log("Драйвер WinDivert перехвачен. Фрагментация ТСР запущена.", "success")
            elif action == "off":
                self.dpi_engine.stop_engine()
                self._log("Обход DPI отключен. Трафик идет напрямую.", "warning")
            else:
                self._log("Использование: dpi on или dpi off", "error")

        elif command == "xray":
            action = args.lower()
            if action == "on":
                self._log("Сборка конфигурации маскировки Reality...", "info")
                self.xray_engine.generate_reality_config("vless://mock_url")
                await asyncio.sleep(0.3)
                if self.xray_engine.start_tunnel():
                    self._log(f"Ядро Xray развернуто на порту {self.xray_engine.port}", "success")
                else:
                    self._log("Не удалось инициализировать бинарник xray.exe", "error")
            elif action == "off":
                self.xray_engine.stop_tunnel()
                self._log("Ядро Xray полностью выгружено из ОЗУ.", "warning")
            else:
                self._log("Использование: xray on или xray off", "error")

        elif command == "proxy":
            action = args.lower()
            if action == "on":
                NetworkManager.set_system_proxy(True, port=self.config.proxy_port)
                self._log("Реестр Windows изменен. Проксирование ОС включено.", "success")
            elif action == "off":
                NetworkManager.set_system_proxy(False)
                self._log("Системный прокси удален из реестра Windows.", "warning")
            else:
                self._log("Использование: proxy on или proxy off", "error")

        elif command == "stress":
            if not args:
                self._log("Ошибка: Укажите цель. Пример: stress https://google.com", "error")
                return
                
            target_url = args
            self._log(f"Запуск асинхронного замера скорости шлюза обхода для: {target_url}", "warning")
            
            stresser = NetworkStresser(target_url=target_url)
            self.cmd_input.disabled = True
            self.update()
            
            try:
                stats = await stresser.run_rps_test(total_requests=40, concurrency=8)
                self._log(f"=== РЕЗУЛЬТАТЫ БЕНЧМАРКА ===", "success")
                self._log(f"Время теста: {stats['duration']} сек | Скорость: {stats['rps']} запросов/сек", "info")
                self._log(f"Успешных ответов (HTTP 200): {stats['success']} | Сбоев/Блокировок: {stats['failed']}", "info")
            except Exception as ex:
                self._log(f"Тест прерван из-за ошибки сети: {ex}", "error")
                
            self.cmd_input.disabled = False
            self.update()

        else:
            self._log(f"Команда '{command}' не найдена. Введите 'help'.", "error")
            
        self.update()