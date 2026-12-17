from dataclasses import dataclass
import os
from dotenv import load_dotenv


@dataclass(frozen=True)
class Config:
    bot_token: str
    super_admin_id: int
    database_url: str


def load_config() -> Config:
    load_dotenv()

    bot_token = os.getenv("BOT_TOKEN", "").strip()
    if not bot_token:
        raise ValueError("BOT_TOKEN is not set in environment / .env")

    raw_admin_id = os.getenv("SUPER_ADMIN_ID", "").strip()
    if not raw_admin_id.isdigit():
        raise ValueError("SUPER_ADMIN_ID must be a numeric Telegram user ID")

    database_url = os.getenv("DATABASE_URL", "").strip()
    if not database_url:
        raise ValueError("DATABASE_URL is not set in environment / .env")

    # Normalize legacy postgres:// URLs for asyncpg compatibility
    if database_url.startswith("postgres://"):
        database_url = database_url.replace("postgres://", "postgresql://", 1)

    return Config(
        bot_token=bot_token,
        super_admin_id=int(raw_admin_id),
        database_url=database_url,
    )
