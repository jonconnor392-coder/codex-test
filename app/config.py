from __future__ import annotations

import os


class Settings:
    def __init__(self) -> None:
        self.database_path = os.getenv("DATABASE_PATH", "serbian_learning.db")


settings = Settings()
