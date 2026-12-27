
from pathlib import Path

# Жоба жолдары
ROOT = Path(__file__).resolve().parents[1]

INPUT_PATH = ROOT / "data" / "clean" / "main.parquet"
OUTPUT_PATH = ROOT / "data" / "clean" / "main_validated.parquet"

REPORTS_DIR = ROOT / "reports"
DOCS_DIR = ROOT / "docs"
CLEAN_DIR = ROOT / "data" / "clean"

# Бастапқы деректер бағандары
COLUMN_MAP = {
    "№": "number",
    "Комбинация профильных предметов": "subject_combination",
    "Всего": "total",
    "Каз": "kaz",
    "Рус": "rus",
    "Англ": "eng",
    "Кол-во преодолевших пороговый уровень": "passed_threshold",
    "Кол-во непреодолевших пороговый уровень": "failed_threshold",
}

# Міндетті бағандар
REQUIRED_COLUMNS = list(COLUMN_MAP.keys())

# Сандық бағандар
NUMERIC_COLUMNS = [
    "№",
    "Всего",
    "Каз",
    "Рус",
    "Англ",
    "Кол-во преодолевших пороговый уровень",
    "Кол-во непреодолевших пороговый уровень",
]

# Шектік мәндер
SCORE_MIN = 0
SCORE_MAX = 140

# MAD талдау параметрлері
MAD_THRESHOLDS = [3.0, 3.5, 4.0]
