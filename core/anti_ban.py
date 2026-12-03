import subprocess
import time

class AntiBanSystem:
    """Система экстренного реагирования и маскировки рабочего места."""
    
    @staticmethod
    def _run_cmd(cmd: list[str]) -> bool:
        """Внутренний помощник для скрытого запуска системных команд Windows."""
        try:
            # Запускаем команду без открытия черного окна cmd.exe
            result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, creationflags=subprocess.CREATE_NO_WINDOW)
            return result.returncode == 0
        except Exception:
            return False

    @classmethod
    def execute_panic_protocol(cls) -> bool:
        """
        Запуск полного цикла протокола 'Паника':
        Сброс сетевых интерфейсов, очистка кэша, обновление DHCP-аренды.
        """
        print("[!] [PANIC] АКТИВАЦИЯ ПРОТОКОЛА ЭКСТРЕННОЙ МАСКИРОВКИ...")
        
        # 1. Очищаем системный кэш сопоставления DNS-имен
        cls._run_cmd(["ipconfig", "/flushdns"])
        time.sleep(0.2)
        
        # 2. Разрываем текущую сессию и освобождаем IP-адрес
        cls._run_cmd(["ipconfig", "/release"])
        print("[*] [PANIC] Текущий IP-адрес успешно сброшен.")
        time.sleep(0.5)
        
        # 3. Запрашиваем у DHCP-сервера сети новый локальный IP-адрес
        dhcp_renew = cls._run_cmd(["ipconfig", "/renew"])
        
        if dhcp_renew:
            print("[+] [PANIC] Протокол завершен. Получен новый сетевой профиль.")
            return True
        else:
            print("[-] [PANIC] DHCP сервер не ответил. Сетевой стек изолирован.")
            return False    