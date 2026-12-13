import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    @property
    def olostep_api_key(self) -> str:
        return os.getenv("OLOSTEP_API_KEY", "")

    @property
    def nvidia_api_key(self) -> str:
        return os.getenv("NVIDIA_API_KEY", "")

config = Config()
