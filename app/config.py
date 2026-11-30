from pydantic_settings import BaseSettings, SettingsConfigDict 
# BaseSettings automatically uploads all settings from enviroment variables
# from configuration files and checks their types

class Settings(BaseSettings):
    DATABASE_URL: str 
    TEST_DATABASE_URL: str
    APP_NAME : str = "Warsaw Alert"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = False
    CORS_ORIGINS: list[str]
    # SettingConfigDict - determines how and from where settings should be loaded
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8"
    )

settings = Settings() #creates an object which contains uplloaded and validated settings 
# Settings() hold the created instance of a class
