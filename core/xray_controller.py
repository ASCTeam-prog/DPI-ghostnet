import subprocess
import json
import os

class XrayController:
    """Контроллер управления бинарным процессом резервного туннеля Xray core."""
    
    def __init__(self, port: int = 10808):
        self.port = port
        self.process = None
        # Путь к нашему бинарнику, который мы скачали в bin/
        self.xray_path = os.path.join("bin", "xray.exe")
        self.config_path = os.path.join("bin", "config.json")

    def generate_reality_config(self, vless_url: str):
        """
        Парсит базовые данные и собирает официальный JSON файл конфигурации 
        для Xray, настраивая локальный Socks/HTTP входящий прокси-порт.
        """
        # (Упрощенная структура генератора для демонстрации структуры, 
        # на практике сюда пишется массив inbound/outbound конфигурации XTLS)
        mock_config = {
            "log": {"loglevel": "warning"},
            "inbounds": [{
                "port": self.port,
                "listen": "127.0.0.1",
                "protocol": "socks",
                "settings": {"udp": True}
            }],
            "outbounds": [{
                "protocol": "vless",
                "settings": {
                    "vnext": [{
                        "address": "server.asc-team.xyz", # Наш условный сервер ASC Team
                        "port": 443,
                        "users": [{"id": "936936ec-xxxx-xxxx-xxxx", "encryption": "none"}]
                    }]
                },
                "streamSettings": {
                    "network": "tcp",
                    "security": "reality",
                    "realitySettings": {"serverName": "www.google.com"} # Маскировка под Google
                }
            }]
        }
        
        with open(self.config_path, "w", encoding="utf-8") as f:
            json.dump(mock_config, f, indent=4)

    def start_tunnel(self):
        """Запускает процесс xray.exe в полностью скрытом режиме фонового процесса."""
        if not os.path.exists(self.xray_path):
            print("[-] [XRAY] Исполняемый файл xray.exe не найден в папке bin/!")
            return False
            
        try:
            # Запускаем процесс, полностью отвязав его от консоли ввода-вывода
            self.process = subprocess.Popen(
                [self.xray_path, "run", "-c", self.config_path],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                creationflags=subprocess.CREATE_NO_WINDOW
            )
            print(f"[+] [XRAY] Ядро запущено. Локальный прокси-порт ожидает: {self.port}")
            return True
        except Exception as e:
            print(f"[-] [XRAY] Не удалось запустить туннель: {e}")
            return False

    def stop_tunnel(self):
        """Принудительно тушит процесс xray.exe и очищает системную память."""
        if self.process:
            self.process.terminate() # Посылаем сигнал закрытия
            self.process.wait()      # Ждем полного освобождения порта
            self.process = None
            print("[-] [XRAY] Процесс туннелирования успешно завершен.")