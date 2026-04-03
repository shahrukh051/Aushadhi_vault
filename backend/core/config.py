import os

class Settings:
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./aushadhi_vault.db")
    SERIAL_BAUD: int = int(os.getenv("SERIAL_BAUD", 9600))
    SERIAL_PORT: str = os.getenv("SERIAL_PORT", "COM3" if os.name == 'nt' else "/dev/ttyUSB0")

settings = Settings()
