"""Streamlit Community Cloud용 진입점."""
from pathlib import Path
from types import SimpleNamespace

import pandas as pd
import streamlit as st

from app.dashboard import show_dashboard
from app.server import night_pharmacies


DATA_DIR = Path(__file__).resolve().parent / "data" / "deploy"


@st.cache_data
def load_data():
    pharmacies = pd.read_csv(DATA_DIR / "pharmacy_clean.csv", encoding="utf-8-sig")
    population = pd.read_csv(DATA_DIR / "population.csv", encoding="utf-8-sig")
    return pharmacies, population.rename(columns={"자치구": "gu"})


def read_csv_results(day, time, population_base):
    pharmacies, population = load_data()
    state = SimpleNamespace(pharmacies=pharmacies, population=population, is_sample=False)
    request = SimpleNamespace(app=SimpleNamespace(state=state))
    return night_pharmacies(request, day, time, "전체", population_base)


show_dashboard(read_csv_results)
