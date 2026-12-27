
import pandas as pd
import pandera.pandas as pa
from pandera import Check


def build_schema():
    return pa.DataFrameSchema(
        {
            "№": pa.Column(
                int,
                checks=Check.greater_than(0),
                nullable=False
            ),

            "Комбинация профильных предметов": pa.Column(
                str,
                nullable=False
            ),

            "Всего": pa.Column(
                int,
                checks=Check.greater_than_or_equal_to(0),
                nullable=False
            ),

            "Каз": pa.Column(
                int,
                checks=Check.greater_than_or_equal_to(0),
                nullable=False
            ),

            "Рус": pa.Column(
                int,
                checks=Check.greater_than_or_equal_to(0),
                nullable=False
            ),

            "Англ": pa.Column(
                int,
                checks=Check.greater_than_or_equal_to(0),
                nullable=False
            ),

            "Кол-во преодолевших пороговый уровень": pa.Column(
                int,
                checks=Check.greater_than_or_equal_to(0),
                nullable=False
            ),

            "Кол-во непреодолевших пороговый уровень": pa.Column(
                int,
                checks=Check.greater_than_or_equal_to(0),
                nullable=False
            ),
        },

        checks=[
            Check(
                lambda df: (
                    df["Кол-во преодолевших пороговый уровень"]
                    + df["Кол-во непреодолевших пороговый уровень"]
                    == df["Всего"]
                ).all(),
                error="Өткен және өтпеген оқушылар саны жалпы санға тең емес"
            )
        ],

       strict=False,
coerce=True,
    )


def validate_dataframe(df: pd.DataFrame):
    schema = build_schema()
    return schema.validate(df, lazy=True)
