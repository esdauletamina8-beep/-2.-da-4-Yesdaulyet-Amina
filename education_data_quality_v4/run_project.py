
import pandas as pd

from src.config import (
    INPUT_PATH,
    OUTPUT_PATH,
    REPORTS_DIR,
    DOCS_DIR,
    CLEAN_DIR,
    REQUIRED_COLUMNS,
    MAD_THRESHOLDS,
)

from src.audit import run_audit

from src.cleaning import (
    normalize_subjects,
    analyze_missing_values,
    clean_numeric_values,
    detect_outliers,
)

from src.schema import validate_dataframe


def main():
    # 1. Қажетті папкаларды дайындау
    for folder in [REPORTS_DIR, DOCS_DIR, CLEAN_DIR]:
        folder.mkdir(parents=True, exist_ok=True)

    # 2. Бастапқы файлды тексеру
    if not INPUT_PATH.exists():
        raise FileNotFoundError(
            f"Бастапқы файл табылмады: {INPUT_PATH}"
        )

    # 3. Деректерді оқу
    df = pd.read_parquet(INPUT_PATH)

    print("\nБАСТАПҚЫ ДЕРЕКТЕР")
    print("Өлшемі:", df.shape)
    print("Бағандары:", df.columns.tolist())

    # 4. Міндетті бағандарды тексеру
    missing_columns = [
        col for col in REQUIRED_COLUMNS
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Міндетті бағандар табылмады: {missing_columns}"
        )

    # 5. Бастапқы аудит
    audit_results = run_audit(df, REPORTS_DIR)

    # 6. Бос мәндерді талдау
    missing_report = analyze_missing_values(df)

    missing_report.to_csv(
        REPORTS_DIR / "missing_values.csv",
        index=False,
        encoding="utf-8-sig"
    )

    # 7. Сандық деректерді реттеу
    cleaned = clean_numeric_values(df)

    # 8. Пән атауларын қалыпқа келтіру
    cleaned, name_map = normalize_subjects(cleaned)

    name_map.to_csv(
        CLEAN_DIR / "name_map.csv",
        index=False,
        encoding="utf-8-sig"
    )

    # 9. Шығыңқы мәндерді анықтау
    comparison, sensitivity = detect_outliers(
        cleaned,
        REPORTS_DIR,
        MAD_THRESHOLDS
    )

    # 10. Pandera арқылы валидация
    validated = validate_dataframe(cleaned)

    # 11. Тексерілген деректерді сақтау
    validated.to_parquet(
        OUTPUT_PATH,
        index=False
    )

    # 12. Сапа есебін дайындау
    quality_text = f"""
# Білім беру деректерінің сапасын бағалау

## 1. Деректер туралы ақпарат

- Жол саны: {len(df)}
- Баған саны: {len(df.columns)}
- Толық қайталанатын жолдар: {audit_results['full_duplicates']}
- Деректер көзі: main.parquet
- Деректер түрі: ҰБТ бейіндік пәндер комбинациялары бойынша жиынтық статистика.

## 2. Missing Values

{missing_report.to_string(index=False)}

Бос мәндердің толық есебі reports/missing_values.csv файлында сақталды.

Бос мәндер автоматты түрде толтырылмады.
Себебі деректер жиынтығы жеке оқушылардың нәтижелері емес,
жиынтық статистика болып табылады.

## 3. Missingness Mechanism

MCAR, MAR және MNAR механизмдерін тек бос мәндердің санымен
анықтау мүмкін емес.

Бұл деректердегі бос мәндердің себебін анықтау үшін
деректерді жинау әдістемесі мен бастапқы дереккөз қажет.

## 4. Outliers

Шығыңқы мәндерді анықтау әдістері:

- IQR
- Z-score
- MAD

Әдістердің нәтижелері reports/outliers_comparison.csv
файлында сақталды.

MAD сезімталдық талдауы:
reports/sensitivity_analysis.csv

Шығыңқы мәндер автоматты түрде жойылған жоқ.

## 5. Data Cleaning

- Сандық бағандардың типтері тексерілді.
- Пән комбинацияларының атаулары қалыпқа келтірілді.
- Бос мәндер талданды.
- Бастапқы атаулар мен қалыпқа келтірілген атаулар name_map.csv файлына жазылды.

## 6. Validation

Pandera арқылы деректер схемасы тексерілді.

Валидациядан өткен жол саны: {len(validated)}

Нәтиже:
data/clean/main_validated.parquet

## 7. Шектеулер

Бұл деректерде жеке оқушының ҰБТ балы, облысы, ауданы және
жылы туралы жеке жазбалар жоқ.

Сондықтан аудандық талдау мен жеке балдарды толтыру
осы деректер жиынтығында орындалмайды.
"""

    (DOCS_DIR / "quality.md").write_text(
        quality_text,
        encoding="utf-8"
    )

    # 13. Cleaning Log
    cleaning_log = """
# Cleaning Log

| № | Операция | Әдіс | Нәтиже |
|---|---|---|---|
| 1 | Деректерді оқу | Pandas, Parquet | Бастапқы файл оқылды |
| 2 | Сапа аудиті | isna(), duplicated() | Аудит есебі жасалды |
| 3 | Missing Values | isna() | Бос мәндер талданды |
| 4 | Сандық бағандар | to_numeric() | Типтер тексерілді |
| 5 | Атауларды қалыпқа келтіру | strip(), replace() | name_map.csv жасалды |
| 6 | Outlier Detection | IQR, Z-score, MAD | Шығыңқы мәндер талданды |
| 7 | Сезімталдық талдауы | MAD thresholds | Нәтижелер сақталды |
| 8 | Валидация | Pandera | Деректер схемасы тексерілді |

Ескерту:
Шығыңқы мәндер автоматты түрде жойылмады.
Бос мәндерге жасанды деректер қосылмады.
"""

    (DOCS_DIR / "cleaning_log.md").write_text(
        cleaning_log,
        encoding="utf-8"
    )

    # 14. Қорытынды
    print("\n" + "=" * 45)
    print("ЖОБА СӘТТІ АЯҚТАЛДЫ!")
    print("=" * 45)

    print("Бастапқы жол саны:", len(df))
    print("Тексерілген жол саны:", len(validated))
    print("Қайталанатын жолдар:", audit_results["full_duplicates"])

    print("\nЖасалған файлдар:")
    print("- quality_audit.csv")
    print("- missing_values.csv")
    print("- numeric_summary.csv")
    print("- outliers_comparison.csv")
    print("- sensitivity_analysis.csv")
    print("- name_map.csv")
    print("- quality.md")
    print("- cleaning_log.md")
    print("- main_validated.parquet")


if __name__ == "__main__":
    main()
