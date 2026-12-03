import asyncio
import random
from gui.theme import ACCENT_CYAN, ACCENT_GREEN, ERROR_RED, WARNING_YELLOW

class MatrixStreamer:
    """
    Фоновый генератор псевдо-сырого сетевого трафика.
    Используется для визуальной демонстрации работы DPI и маскировки на парах.
    """
    def __init__(self, log_panel):
        self.log_panel = log_panel  # Ссылка на панель логов, куда будем слать спам
        self._is_running = False    # Флаг состояния генератора
        
        # Заготовки для генерации псевдо-логов
        self.protocols = ["TCP", "UDP", "TLSv1.3", "DNS", "HTTP/2"]
        self.spoof_methods = ["FRAGMENTATION", "SNI_SPOOF", "TTL_MOD", "HOST_MIX"]
        
    def generate_fake_packet(self) -> tuple[str, str]:
        """Генерирует случайную строку сетевого события и определяет её тип."""
        rand_val = random.random()
        
        if rand_val < 0.15:
            # Имитация блокировки или перехвата ТСПУ
            ip = f"10.242.{random.randint(1,254)}.{random.randint(1,254)}"
            return f"DPI_TRIGGER: Обнаружен сигнатурный паттерн на {ip}. Запуск обхода...", "warning"
            
        elif rand_val < 0.30:
            # Имитация успешной модификации пакета
            method = random.choice(self.spoof_methods)
            size = random.randint(40, 1500)
            return f"PACKET_MOD [{method}]: Отправлен измененный сегмент (размер: {size}B)", "success"
            
        elif rand_val < 0.45:
            # Имитация ошибки сети
            return f"SOCKET_WARN: Превышено время ожидания ответа от удаленного шлюза. Реконнект...", "error"
            
        else:
            # Обычный фоновый поток пакетов (HEX-дамп)
            hex_dump = " ".join(f"{random.randint(0, 255):02X}" for _ in range(6))
            proto = random.choice(self.protocols)
            port = random.choice([80, 443, 53, 8080])
            return f"RAW_DATA_FLOW: {proto} src_port:{port} payload:[{hex_dump}...] INBOUND", "info"

    async def _stream_loop(self):
        """Внутренний асинхронный цикл генерации."""
        while self._is_running:
            # Генерируем фейковую строку
            msg, log_type = self.generate_fake_packet()
            # Безопасно пушим её в нашу стеклянную панель логов
            self.log_panel.add_log(msg, log_type)
            # Случайная пауза между пакетами (от 0.1 до 0.4 секунды) для реалистичности
            await asyncio.sleep(random.uniform(0.1, 0.4))

    def start(self):
        """Запуск генератора трафика."""
        if not self._is_running:
            self._is_running = True
            # Запускаем асинхронную задачу в общем цикле Flet
            asyncio.create_task(self._stream_loop())
            self.log_panel.add_log("Cyber-Stream Matrix подсистема УСПЕШНО ЗАПУЩЕНА", "success")

    def stop(self):
        """Остановка генератора трафика."""
        if self._is_running:
            self._is_running = False
            self.log_panel.add_log("Cyber-Stream Matrix подсистема временно ПРИОСТАНОВЛЕНА", "warning")
            
    def is_active(self) -> bool:
        return self._is_running