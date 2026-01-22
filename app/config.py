from pydantic_settings import BaseSettings
from pathlib import Path


class Settings(BaseSettings):
    app_name: str = "CallMeRemainder"
    debug: bool = False
    database_url: str = "sqlite:///./reminders.db"
    
    # Vapi configuration
    vapi_api_key: str = ""
    vapi_phone_number_id: str = ""  # Optional, if required by Vapi
    vapi_assistant_id: str = ""  # Optional, assistant ID if using assistant-based calls
    
    # Worker configuration
    worker_check_interval_seconds: int = 30
    vapi_retry_attempts: int = 3
    
    class Config:
        env_file = ".env"
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Ensure database_url is valid - if empty from env, use default
        if not self.database_url or self.database_url.strip() == "":
            db_path = Path.cwd() / "reminders.db"
            self.database_url = f"sqlite:///{db_path.absolute()}"
        # Normalizing SQLite URL to use absolute path
        elif self.database_url.startswith("sqlite:///./"):
            db_path = Path.cwd() / self.database_url.replace("sqlite:///./", "")
            self.database_url = f"sqlite:///{db_path.absolute()}"


settings = Settings()
