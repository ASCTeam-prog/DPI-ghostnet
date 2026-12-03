import os
import psutil

class CpuOptimizer:
    """
    Класс для низкоуровневой оптимизации работы процессора.
    Отвечает за изоляцию процесса ASC GhostNet DPI на отдельном ядре CPU.
    """
    
    @staticmethod
    def isolate_process():
        """
        Определяет конфигурацию процессора и жестко привязывает 
        текущую программу к самому последнему логическому потоку.
        """
        try:
            # 1. Получаем уникальный идентификатор (PID) нашей запущенной программы
            current_pid = os.getpid()
            process = psutil.Process(current_pid)
            
            # 2. Считаем общее количество логических ядер (потоков) CPU вашего ПК
            total_cores = psutil.cpu_count()
            
            # Если система вернула бред или не смогла определить ядра
            if total_cores is None or total_cores < 1:
                print("[-] [CPU_OPT] Не удалось определить конфигурацию CPU. Оставляем настройки ОС.")
                return None
                
            # 3. Вычисляем индекс последнего ядра.
            # В процессорах нумерация всегда идет с нуля (например, если ядер 8, то их индексы: 0-7).
            # Поэтому индекс последнего ядра — это (общее количество - 1).
            last_core_index = total_cores - 1
            
            # 4. Задаем процессу жесткую привязку (Affinity) к выбранному ядру.
            # Метод принимает именно список, поэтому передаем [last_core_index]
            process.cpu_affinity([last_core_index])
            
            print(f"[+] [CPU_OPT] Процесс [{current_pid}] успешно изолирован на ядре CPU_{last_core_index}")
            return last_core_index

        except AttributeError:
            # На некоторых специфических или урезанных сборках Windows метод cpu_affinity может быть недоступен
            print("[-] [CPU_OPT] Данная ОС не поддерживает прямое управление привязкой к ядрам.")
            return None
        except Exception as e:
            print(f"[-] [CPU_OPT] Непредвиденная ошибка при попытке оптимизации ядер: {e}")
            return None

# Локальный тест модуля (сработает только при прямом запуске этого файла)
if __name__ == "__main__":
    print("--- Запуск локального теста модуля CPU Optimizer ---")
    allocated_core = CpuOptimizer.isolate_process()
    if allocated_core is not None:
        print(f"[TEST_OK] Модуль оптимизации полностью исправен. Выделено ядро: {allocated_core}")