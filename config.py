from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
INSTANCE_DIR = BASE_DIR / "instance"
DATABASE_PATH = INSTANCE_DIR / "medibridge.db"
SECRET_KEY = "medibridge-demo-secret-change-before-deployment"
