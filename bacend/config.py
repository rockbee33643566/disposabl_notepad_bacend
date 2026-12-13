from dataclasses import dataclass
from os import getenv

from dotenv import load_dotenv


@dataclass
class Config:
    db_url: str


def get_config():
    load_dotenv()
    db_url = getenv("DB_URL")
    if db_url is None:
        raise RuntimeError("DB_URL environment variable is not set")

    return Config(db_url=db_url)


config = get_config()
