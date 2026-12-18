import os
from dotenv import load_dotenv
from typing import Final

load_dotenv()

DATABASE_URL: Final[str | None] = os.getenv("DATABASE_URL")
SECRET_KEY: Final[str | None] = os.environ.get("SECRET_KEY")
