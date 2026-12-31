from pathlib import Path
from secrets import token_hex

root = Path(__file__).resolve().parent
if __name__ == "__main__":
    (root / "Database/schema.sql").chmod(0o644)
    pw = token_hex(24)
    with (root / ".env").open("x") as f:
        (root / ".env").chmod(0o600)
        print(
            "POSTGRES_PASSWORD=" + pw,
            f"DATABASE_URL=postgresql://postgres:{pw}@127.0.0.1:5432/fraud",
            "REDIS_URL=redis://127.0.0.1:6379/0",
            "JWT_SECRET=" + token_hex(32),
            sep="\n",
            file=f,
        )
