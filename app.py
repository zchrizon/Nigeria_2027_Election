from datetime import datetime
from pathlib import Path

import pandas as pd
import streamlit as st


RESULTS_FILE = Path("results.csv")

PARTIES = ["APC", "PDP", "ADC", "LP", "ZLP", "ACCORD", "NNPP"]

STATES = [
    "Abia",
    "Adamawa",
    "Akwa Ibom",
    "Anambra",
    "Bauchi",
    "Bayelsa",
    "Benue",
    "Borno",
    "Cross River",
    "Delta",
    "Ebonyi",
    "Edo",
    "Ekiti",
    "Enugu",
    "Gombe",
    "Imo",
    "Jigawa",
    "Kaduna",
    "Kano",
    "Katsina",
    "Kebbi",
    "Kogi",
    "Kwara",
    "Lagos",
    "Nasarawa",
    "Niger",
    "Ogun",
    "Ondo",
    "Osun",
    "Oyo",
    "Plateau",
    "Rivers",
    "Sokoto",
    "Taraba",
    "Yobe",
    "Zamfara",
]


def load_data() -> pd.DataFrame:
    if RESULTS_FILE.exists():
        return pd.read_csv(RESULTS_FILE)
    columns = [
        "timestamp",
        "state",
        "lga",
        "ward",
        "polling_unit",
        "officer",
    ] + [p.lower() for p in PARTIES] + ["total_valid_votes"]
    return pd.DataFrame(columns=columns)


def append_result(record: dict) -> None:
    df_new = pd.DataFrame([record])
    header = not RESULTS_FILE.exists()
    df_new.to_csv(RESULTS_FILE, mode="a", index=False, header=header)


def render_data_entry():
    st.subheader("Submit Polling Unit Result")
    with st.form("result_form"):
        state = st.selectbox("State", STATES)
        lga = st.text_input("LGA")
        ward = st.text_input("Ward")
        polling_unit = st.text_input("Polling Unit Code")
        officer = st.text_input("Collection Officer Name")

        st.markdown("### Party Votes")
        cols = st.columns(4)
        votes = {}
        for index, party in enumerate(PARTIES):
            col = cols[index % 4]
            with col:
                votes[party] = st.number_input(
                    f"{party} votes",
                    min_value=0,
                    step=1,
                    key=f"votes_{party}",
                )

        submitted = st.form_submit_button("Submit Result")

    if submitted:
        total_valid = int(sum(votes.values()))
        if not lga or not ward or not polling_unit:
            st.error("Please fill in LGA, Ward, and Polling Unit Code.")
            return
        if total_valid == 0:
            st.error("Please enter at least one vote for a party.")
            return

        record = {
            "timestamp": datetime.utcnow().isoformat(),
            "state": state,
            "lga": lga,
            "ward": ward,
            "polling_unit": polling_unit,
            "officer": officer,
        }
        for party in PARTIES:
            record[party.lower()] = int(votes[party])
        record["total_valid_votes"] = total_valid

        append_result(record)
        st.success("Result submitted successfully.")


def render_dashboard():
    st.subheader("Dashboard and Reports")
    df = load_data()
    if df.empty:
        st.info("No results submitted yet.")
        return

    party_columns = [p.lower() for p in PARTIES]

    st.markdown("### National Party Performance")
    national_totals = df[party_columns].sum()
    national_totals.index = [p.upper() for p in national_totals.index]
    st.dataframe(national_totals.to_frame("Total Votes"))
    st.bar_chart(national_totals)

    st.markdown("### State-Level View")
    states_with_data = sorted(df["state"].dropna().unique().tolist())
    state_filter = st.selectbox(
        "Select state",
        ["All States"] + states_with_data,
    )
    if state_filter == "All States":
        state_df = df
    else:
        state_df = df[df["state"] == state_filter]

    state_totals = state_df[party_columns].sum()
    state_totals.index = [p.upper() for p in state_totals.index]
    st.dataframe(state_totals.to_frame("Total Votes"))
    st.bar_chart(state_totals)

    st.markdown("### Reporting Trend Over Time")
    df_time = df.copy()
    df_time["timestamp"] = pd.to_datetime(df_time["timestamp"])
    df_time = df_time.sort_values("timestamp")
    trend_df = df_time.set_index("timestamp")[party_columns].cumsum()
    trend_df.columns = [p.upper() for p in trend_df.columns]
    st.line_chart(trend_df)


def main():
    st.set_page_config(
        page_title="Nigeria 2027 Election Dashboard",
        layout="wide",
    )
    st.title("Nigeria 2027 Election Dashboard and Reports")
    st.caption(
        "Collect polling unit results and visualize trends by party and state."
    )

    page = st.sidebar.radio(
        "Navigation",
        ["Data Entry", "Dashboard and Reports"],
    )

    if page == "Data Entry":
        render_data_entry()
    else:
        render_dashboard()


if __name__ == "__main__":
    main()

