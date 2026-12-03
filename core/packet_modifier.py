import threading
import pydivert
import logging

# Настройка базового логгера для вывода в консоль CMD
logging.basicConfig(level=logging.INFO, format="[%(levelname)s] [%(asctime)s] %(message)s")

class PacketModifier:
    """
    Продвинутый движок модификации сетевых пакетов на уровне ядра ОС.
    Использует WinDivert для перехвата и фрагментации TCP-сегментов (HTTP/TLS Client Hello).
    """
    def __init__(self, fragment_size=2):
        self.fragment_size = fragment_size if fragment_size > 0 else 2
        self._is_running = False
        self._handle = None
        self._thread = None

    def start_engine(self):
        """Запуск петли перехвата в отдельном безопасном потоке."""
        if self._is_running:
            return False
            
        self._is_running = True
        # Фильтр WinDivert: перехватываем только ИСХОДЯЩИЙ TCP трафик на 80/443 порты, 
        # у которого длина полезной нагрузки (Payload) больше нуля.
        divert_filter = "outbound and tcp and (tcp.DstPort == 443 or tcp.DstPort == 80) and tcp.PayloadLength > 0"
        
        try:
            self._handle = pydivert.WinDivert(divert_filter)
            self._handle.open()
            
            self._thread = threading.Thread(target=self._packet_loop, daemon=True)
            self._thread.start()
            return True
        except Exception as e:
            self._is_running = False
            if self._handle:
                self._handle.close()
            print(f"[-] [DPI_ENGINE] Ошибка инициализации драйвера WinDivert: {e}")
            return False

    def stop_engine(self):
        """Безопасная остановка движка и освобождение дескриптора ядра."""
        if not self._is_running:
            return False
            
        self._is_running = False
        if self._handle:
            try:
                self._handle.close()
            except:
                pass
        if self._thread:
            self._thread.join(timeout=1.0)
        return True

    def _packet_loop(self):
        """
        Главная петля перехвата. Работает на уровне ядра.
        Защищена от падений при аномальных пакетах.
        """
        print("[+] [DPI_ENGINE] Активный обход через фрагментацию ЗАПУЩЕН.")
        
        while self._is_running:
            try:
                # Блокирующее чтение пакета из сетевого стека
                packet = self._handle.recv()
                
                # Защита: если флаг сменился во время ожидания пакета
                if not self._is_running:
                    break

                # Проверяем наличие payload. Драйвер pydivert возвращает его как memoryview
                if packet.payload:
                    # РЕШЕНИЕ ПРОБЛЕМЫ: явно переводим memoryview в неизменяемый массив байт
                    raw_payload = bytes(packet.payload)
                    payload_len = len(raw_payload)

                    # Если пакет слишком мелкий или уже равен размеру фрагмента — шлем как есть
                    if payload_len <= self.fragment_size:
                        self._handle.send(packet)
                        continue

                    # --- СТРАТЕГИЯ ФРАГМЕНТАЦИИ TCP СТРИМА ---
                    # ШАГ 1: Вырезаем первый фрагмент
                    chunk1 = raw_payload[:self.fragment_size]
                    chunk2 = raw_payload[self.fragment_size:]

                    # Настраиваем первый пакет и отправляем в сеть
                    packet.payload = chunk1
                    self._handle.send(packet)

                    # ШАГ 2: Корректируем Sequence Number для второго пакета!
                    # Пакет шлется следом, но его TCP Seq должен быть увеличен на размер chunk1.
                    # WinDivert автоматически пересчитает контрольные суммы (checksum) при отправке.
                    packet.tcp.seq_num = (packet.tcp.seq_num + len(chunk1)) & 0xFFFFFFFF
                    packet.payload = chunk2
                    
                    self._handle.send(packet)
                else:
                    # Если payload пустой (например pure ACK), просто пропускаем его дальше
                    self._handle.send(packet)

            except OSError:
                # Возникает штатно при закрытии handle методом stop_engine()
                break
            except Exception as e:
                # Перехватываем любые непредвиденные ошибки, чтобы петля не умирала
                print(f"[-] [DPI_ENGINE] Ошибка петли перехвата: {e}")
                # Если пакет вылетел с ошибкой, пытаемся не вешать сеть пользователю
                try:
                    if 'packet' in locals():
                        self._handle.send(packet)
                except:
                    pass

        print("[*] [DPI_ENGINE] Петля перехвата WinDivert успешно остановлена.")