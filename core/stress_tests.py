import aiohttp
import asyncio
import time

class NetworkStresser:
    """Модуль асинхронного нагрузочного тестирования сетевых узлов (RPS Benchmarking)."""
    
    def __init__(self, target_url: str = "https://www.google.com"):
        self.target_url = target_url
        self._is_testing = False

    async def _fetch(self, session: aiohttp.ClientSession) -> int:
        """Делает один быстрый асинхронный запрос и возвращает HTTP-статус."""
        try:
            async with session.get(self.target_url, timeout=2.0) as response:
                return response.status
        except Exception:
            return 0 # Если сервер лег или таймаут — возвращаем 0

    async def run_rps_test(self, total_requests: int = 50, concurrency: int = 10) -> dict:
        """
        Запускает пачку параллельных асинхронных запросов.
        Возвращает детальную статистику по скорости и успешности пробива.
        """
        self._is_testing = True
        start_time = time.time()
        
        # Настраиваем лимиты одновременных подключений
        connector = aiohttp.TCPConnector(limit=concurrency)
        success_count = 0
        fail_count = 0
        
        print(f"[*] [STRESS] Старт бенчмарка: {self.target_url} ({total_requests} запросов)...")
        
        async with aiohttp.ClientSession(connector=connector) as session:
            # Создаем пул задач
            tasks = [self._fetch(session) for _ in range(total_requests)]
            # Асинхронно взрываем сеть выполнением всех задач сразу
            results = await asyncio.gather(*tasks)
            
            # Считаем результаты
            for status in results:
                if status == 200:
                    success_count += 1
                else:
                    fail_count += 1
                    
        end_time = time.time()
        total_duration = end_time - start_time
        rps = total_requests / total_duration if total_duration > 0 else total_requests
        
        self._is_testing = False
        
        return {
            "duration": round(total_duration, 2),
            "rps": round(rps, 1),
            "success": success_count,
            "failed": fail_count
        }