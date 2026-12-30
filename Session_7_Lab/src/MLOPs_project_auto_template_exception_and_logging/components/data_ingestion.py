import pandas as pd
from sklearn.model_selection import train_test_split

from ..utils import ROOT


def load_split():
    data = pd.read_csv(ROOT / "diabetes.csv")
    return train_test_split(
        data.drop(columns="Outcome"),
        data["Outcome"],
        test_size=0.3,
        random_state=42,
        stratify=data["Outcome"],
    )
