
import numpy as np
import pandas as pd


def normalize_subjects(df: pd.DataFrame):
    result = df.copy()

    column = "Комбинация профильных предметов"

    result["subject_original"] = result[column].astype("string")

    result[column] = (
        result[column]
        .str.strip()
        .str.replace(r"\s+", " ", regex=True)
    )

    name_map = (
        result[["subject_original", column]]
        .drop_duplicates()
        .sort_values("subject_original", na_position="last")
    )

    return result, name_map


def analyze_missing_values(df: pd.DataFrame):
    missing = df.isna().sum()

    result = pd.DataFrame({
        "column": missing.index,
        "missing_count": missing.values,
        "missing_percent": (
            df.isna().mean().values * 100
        ).round(2),
    })

    return result


def clean_numeric_values(df: pd.DataFrame):
    result = df.copy()

    numeric_columns = [
        "Всего",
        "Каз",
        "Рус",
        "Англ",
        "Кол-во преодолевших пороговый уровень",
        "Кол-во непреодолевших пороговый уровень",
    ]

    for column in numeric_columns:
        if column in result.columns:
            result[column] = pd.to_numeric(
                result[column], errors="coerce"
            )

    return result


def detect_outliers(df: pd.DataFrame, reports_dir, thresholds):
    reports_dir.mkdir(parents=True, exist_ok=True)

    numeric_columns = [
        "Всего",
        "Каз",
        "Рус",
        "Англ",
        "Кол-во преодолевших пороговый уровень",
        "Кол-во непреодолевших пороговый уровень",
    ]

    results = []

    for column in numeric_columns:
        if column not in df.columns:
            continue

        x = pd.to_numeric(df[column], errors="coerce")
        valid = x.dropna()

        if valid.empty:
            continue

        q1 = valid.quantile(0.25)
        q3 = valid.quantile(0.75)
        iqr = q3 - q1

        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr

        iqr_count = int(((x < lower) | (x > upper)).sum())

        std = valid.std()

        if pd.notna(std) and std > 0:
            z_score = (x - valid.mean()) / std
            z_count = int((z_score.abs() > 3).sum())
        else:
            z_count = 0

        median = valid.median()
        mad = (valid - median).abs().median()

        if pd.notna(mad) and mad > 0:
            robust_z = 0.6745 * (x - median) / mad
            mad_count = int((robust_z.abs() > 3.5).sum())
        else:
            robust_z = pd.Series(np.nan, index=df.index)
            mad_count = 0

        results.append({
            "column": column,
            "IQR_outliers": iqr_count,
            "Z_score_outliers": z_count,
            "MAD_outliers": mad_count,
        })

    comparison = pd.DataFrame(results)

    comparison.to_csv(
        reports_dir / "outliers_comparison.csv",
        index=False,
        encoding="utf-8-sig"
    )

    sensitivity = []

    for column in numeric_columns:
        if column not in df.columns:
            continue

        x = pd.to_numeric(df[column], errors="coerce").dropna()

        if x.empty:
            continue

        median = x.median()
        mad = (x - median).abs().median()

        for threshold in thresholds:
            if pd.notna(mad) and mad > 0:
                robust_z = 0.6745 * (x - median) / mad
                count = int((robust_z.abs() > threshold).sum())
            else:
                count = 0

            sensitivity.append({
                "column": column,
                "MAD_threshold": threshold,
                "outlier_count": count,
            })

    sensitivity_df = pd.DataFrame(sensitivity)

    sensitivity_df.to_csv(
        reports_dir / "sensitivity_analysis.csv",
        index=False,
        encoding="utf-8-sig"
    )

    return comparison, sensitivity_df
