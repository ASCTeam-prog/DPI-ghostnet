import winreg
import subprocess

class NetworkManager:
    """Класс контроля системных прокси-серверов и DNS-адресов Windows."""
    
    REG_PATH = r"Software\Microsoft\Windows\CurrentVersion\Internet Settings"

    @classmethod
    def set_system_proxy(cls, enabled: bool, port: int = 10808):
        """Включает или выключает системный прокси-сервер через реестр Windows."""
        try:
            # Открываем ветку интернет-настроек в реестре для записи
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, cls.REG_PATH, 0, winreg.KEY_WRITE) as key:
                if enabled:
                    # Прописываем локальный адрес нашего будущего Xray туннеля
                    winreg.SetValueEx(key, "ProxyServer", 0, winreg.REG_SZ, f"127.0.0.1:{port}")
                    winreg.SetValueEx(key, "ProxyEnable", 0, winreg.REG_DWORD, 1)
                    print(f"[+] [NET] Системный прокси перенаправлен на порт {port}")
                else:
                    # Полностью отключаем проксирование в ОС
                    winreg.SetValueEx(key, "ProxyEnable", 0, winreg.REG_DWORD, 0)
                    print("[+] [NET] Системный прокси успешно отключен.")
        except Exception as e:
            print(f"[-] [NET] Ошибка манипуляции с реестром Windows: {e}")

    @staticmethod
    def set_secure_dns(interface_name: str = "Ethernet", dns: str = "1.1.1.1") -> bool:
        """Принудительно выставляет безопасный DNS на выбранный адаптер."""
        try:
            # Формируем команду netsh для жесткой смены DNS
            cmd = ["netsh", "interface", "ipv4", "set", "dnsservers", interface_name, "static", dns, "primary"]
            result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, creationflags=subprocess.CREATE_NO_WINDOW)
            if result.returncode == 0:
                print(f"[+] [NET] DNS для адаптера [{interface_name}] изменен на {dns}")
                return True
            return False
        except Exception as e:
            print(f"[-] [NET] Не удалось изменить системный DNS: {e}")
            return False