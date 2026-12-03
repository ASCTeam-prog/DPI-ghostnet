import json
import os
from pydantic import BaseModel, Field

# Имя файла конфигурации в корне проекта
CONFIG_FILE = "ghostnet_config.json"

class ConfigModel(BaseModel):
    """
    Pydantic-модель для строгой валидации настроек приложения.
    Если в JSON будет мусор, Pydantic сразу об этом скажет.
    """
    fragment_size: int = Field(default=2, ge=1, le=15, description="Размер фрагментации TCP-окна (в байтах)")
    sni_strategy: str = Field(default="fake_letter", description="Стратегия подмены SNI (fake_letter, split, hex_mod)")
    dns_primary: str = Field(default="1.1.1.1", description="Первичный безопасный DNS-сервер")
    dns_secondary: str = Field(default="8.8.8.8", description="Вторичный безопасный DNS-сервер")
    proxy_port: int = Field(default=10808, ge=1024, le=65535, description="Локальный порт для Xray туннеля")
    matrix_speed: float = Field(default=0.2, ge=0.05, le=2.0, description="Скорость анимации матрицы логов")

class ConfigManager:
    """Центральный узел управления конфигурацией софта."""
    
    @staticmethod
    def load_config() -> ConfigModel:
        """Загружает конфиг из JSON или создает дефолтный, если файла нет."""
        if not os.path.exists(CONFIG_FILE):
            # Если файла нет, генерируем дефолтный конфиг
            default_config = ConfigModel()
            ConfigManager.save_config(default_config)
            return default_config
            
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                return ConfigModel(**data) # Валидация через Pydantic
        except Exception as e:
            print(f"[-] [CONFIG] Ошибка чтения конфига: {e}. Откат на дефолт.")
            return ConfigModel()

    @staticmethod
    def save_config(config: ConfigModel):
        """Сохраняет текущий объект конфигурации в читаемый JSON-файл."""
        try:
            with open(CONFIG_FILE, "w", encoding="utf-8") as f:
                # Превращаем модель в словарь и сохраняем с красивыми отступами
                json.dump(config.model_dump(), f, indent=4, ensure_ascii=False)
                print("[+] [CONFIG] Настройки успешно сохранены в файл.")
        except Exception as e:
            print(f"[-] [CONFIG] Не удалось сохранить конфиг: {e}")