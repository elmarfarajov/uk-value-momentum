"""Interactive dashboard: ``ukf dashboard`` (or ``streamlit run src/ukfactors/dashboard.py``).

Four tabs:

* **Factors**: growth of one pound, the summary table and correlations for any set of UK factors
  over any window;
* **Risk**: drawdowns, a trailing Sharpe ratio and calendar-year returns;
* **Mix**: a fixed-weight combination of the factors, against its parts;
* **Gallery**: the project's 184 charts, by day.

The numbers come from the same panel as the analysis (``ukfactors.panel.build``), so the
dashboard needs the raw data downloaded with ``ukf data fetch``. The calculations live in
``ukfactors.explore`` and are tested there; this file only lays them out.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

from ukfactors import explore, gallery, panel
from ukfactors.data import store

IMAGES = Path(__file__).resolve().parents[2] / "docs" / "images"


@st.cache_data(show_spinner="Building the factor panel")
def load(root: str) -> pd.DataFrame:
    """The factor panel, cached per data directory (``$UKF_DATA`` can point elsewhere)."""
    return explore.factors(panel.build(Path(root)))


def label(column: str) -> str:
    return explore.FACTOR_LABELS.get(column, column)


def pct(frame: pd.DataFrame) -> pd.DataFrame:
    shown = frame.copy()
    for c in ("mean", "vol", "max_drawdown"):
        if c in shown:
            shown[c] = shown[c].map("{:.1%}".format)
    for c in ("sharpe", "t_nw"):
        if c in shown:
            shown[c] = shown[c].map("{:.2f}".format)
    return shown


def main() -> None:
    st.set_page_config(page_title="UK value and momentum", layout="wide")
    st.title("Value and momentum in the UK, 1972-2026")
    try:
        data = load(str(store.data_root()))
    except FileNotFoundError:
        st.error(f"No raw data under {store.data_root()}. Run `ukf data fetch` first; the gallery tab still works.")
        data = pd.DataFrame()

    tabs = st.tabs(["Factors", "Risk", "Mix", "Gallery"])
    if not data.empty:
        names = list(data.columns)
        chosen = st.sidebar.multiselect(
            "Factors", names, default=[c for c in ("HML", "UMD", "QMJ") if c in names], format_func=label
        )
        first, last = data.index.min().to_pydatetime(), data.index.max().to_pydatetime()
        start, end = st.sidebar.slider("Window", min_value=first, max_value=last, value=(first, last), format="YYYY-MM")
        returns = explore.window(data[chosen], start, end) if chosen else pd.DataFrame()

        with tabs[0]:
            if returns.empty:
                st.info("Choose at least one factor in the sidebar.")
            else:
                st.subheader("Growth of one pound")
                st.line_chart(explore.cumulative(returns))
                st.subheader("Summary")
                st.dataframe(pct(explore.summary(returns)))
                st.subheader("Correlations")
                st.dataframe(explore.correlations(returns).round(2))
        with tabs[1]:
            if not returns.empty:
                st.subheader("Drawdowns")
                st.area_chart(explore.drawdowns(returns))
                months = st.select_slider("Trailing window (months)", options=[24, 36, 60, 120], value=60)
                st.subheader(f"Trailing {months}-month Sharpe ratio")
                st.line_chart(explore.rolling_sharpe(returns, months))
                which = st.selectbox("Calendar-year returns of", chosen, format_func=label)
                st.bar_chart(explore.calendar(returns[which])["return"])
        with tabs[2]:
            if not returns.empty:
                st.write("Weights scale each long/short factor's exposure; they need not sum to one.")
                cols = st.columns(len(chosen))
                equal = round(1.0 / len(chosen), 2)
                weights = {c: col.number_input(c, value=equal, step=0.05) for c, col in zip(chosen, cols, strict=True)}
                try:
                    combo = explore.mix(returns, weights)
                except ValueError as exc:
                    st.warning(str(exc))
                else:
                    frame = pd.concat([returns.loc[combo.index], combo], axis=1)
                    st.line_chart(explore.cumulative(frame))
                    st.dataframe(pct(explore.summary(frame)))

    with tabs[3]:
        days = gallery.DAYS
        day = st.selectbox("Day", list(days), format_func=lambda d: f"Day {d}: {days[d]}")
        for item in gallery.items():
            if item.day != day:
                continue
            file = IMAGES / item.filename
            st.markdown(f"**{item.title}**: {item.description}")
            if file.exists():
                st.image(str(file))
            else:
                st.caption(f"{item.filename} is not drawn yet; run `ukf gallery`.")


main()
