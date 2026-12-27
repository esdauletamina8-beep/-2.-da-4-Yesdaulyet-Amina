
import pandas as pd


def run_audit(df: pd.DataFrame, reports_dir):
    reports_dir.mkdir(parents=True, exist_ok=True)

    total_rows = len(df)

    # 1. Әр бағанның сапасын тексеру
    audit = pd.DataFrame({
        "column": df.columns,
        "dtype": [str(df[c].dtype) for c in df.columns],
        "missing_count": [
            int(df[c].isna().sum()) for c in df.columns
        ],
        "missing_percent": [
            round(float(df[c].isna().mean() * 100), 2)
            if total_rows else 0
            for c in df.columns
        ],
        "unique_count": [
            int(df[c].nunique(dropna=True)) for c in df.columns
        ],
    })

    audit.to_csv(
        reports_dir / "quality_audit.csv",
        index=False,
        encoding="utf-8-sig"
    )

    # 2. Қайталанатын жолдарды тексеру
    full_duplicates = int(df.duplicated().sum())

    # 3. Сандық бағандарды тексеру
    numeric_columns = df.select_dtypes(
        include="number"
    ).columns.tolist()

    numeric_summary = df[numeric_columns].describe().T
    numeric_summary.to_csv(
        reports_dir / "numeric_summary.csv",
        encoding="utf-8-sig"
    )

    # 4. Пән комбинацияларын тексеру
    subject_column = "Комбинация профильных предметов"

    if subject_column in df.columns:
        subject_variants = (
            df[subject_column]
            .value_counts(dropna=False)
            .rename_axis("subject_combination")
            .reset_index(name="count")
        )
    else:
        subject_variants = pd.DataFrame()

    subject_variants.to_csv(
        reports_dir / "subject_variants.csv",
        index=False,
        encoding="utf-8-sig"
    )

    # 5. Жалпы сан мен шекті деңгейден өткен/өтпегендерді салыстыру
    consistency_errors = 0

    required = [
        "Всего",
        "Кол-во преодолевших пороговый уровень",
        "Кол-во непреодолевших пороговый уровень",
    ]

    if all(col in df.columns for col in required):
        comparison = (
            df["Кол-во преодолевших пороговый уровень"]
            + df["Кол-во непреодолевших пороговый уровень"]
        )

        consistency_errors = int(
            (comparison != df["Всего"]).sum()
        )

    # 6. Теріс мәндерді тексеру
    negative_values = {}

    for col in numeric_columns:
        if col != "№":
            negative_values[col] = int((df[col] < 0).sum())

    # 7. Есеп нәтижелерін шығару
    print("\n=== DATA QUALITY AUDIT ===")
    print(audit.to_string(index=False))

    print(f"\nЖолдар саны: {total_rows}")
    print(f"Бағандар саны: {len(df.columns)}")
    print(f"Толық қайталанатын жолдар: {full_duplicates}")
    print(f"Жалпы сан сәйкессіздігі: {consistency_errors}")

    print("\nТеріс мәндер:")
    for col, count in negative_values.items():
        print(f"{col}: {count}")

    print("\nСандық сипаттамалар:")
    print(numeric_summary.to_string())

    return {
        "audit": audit,
        "full_duplicates": full_duplicates,
        "numeric_summary": numeric_summary,
        "subject_variants": subject_variants,
        "consistency_errors": consistency_errors,
        "negative_values": negative_values,
    }
