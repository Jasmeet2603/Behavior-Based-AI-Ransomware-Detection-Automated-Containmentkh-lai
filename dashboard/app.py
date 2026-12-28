import os

import streamlit as st
import requests
import pandas as pd
import plotly.express as px


API_URL = os.getenv(
    "API_URL",
    "http://127.0.0.1:8000"
)

st.set_page_config(
    page_title="AI Ransomware Defender",
    page_icon="🛡️",
    layout="wide"
)

st.title("🛡️ AI Ransomware Defender")
st.caption("Endpoint Security Monitoring System")

st.sidebar.title("Control Panel")
st.sidebar.info("Day 1 — Telemetry Monitoring")

auto_refresh = st.sidebar.toggle(
    "Automatic refresh",
    value=True
)

st.sidebar.button("Refresh now")


def fetch_data(endpoint):
    response = requests.get(
        f"{API_URL}{endpoint}",
        timeout=5
    )

    response.raise_for_status()
    return response.json()


@st.fragment(
    run_every="3s" if auto_refresh else None
)
def render_dashboard():

    try:
        fetch_data("/health")

        stats = fetch_data("/events/stats")
        events = fetch_data("/events?limit=1000")

        st.success("Backend connected")

    except (requests.RequestException, ValueError):
        st.error("Backend unavailable. Start FastAPI.")
        return

    counts = stats["event_counts"]

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Observed Endpoints",
        stats["total_hosts"]
    )

    c2.metric(
        "Total Events",
        stats["total_events"]
    )

    c3.metric(
        "File Modifications",
        counts.get("file_modified", 0)
    )

    c4.metric(
        "File Renames",
        counts.get("file_renamed", 0)
    )

    st.divider()

    if not events:
        st.info("Waiting for endpoint telemetry...")
        return

    df = pd.DataFrame(events)

    df["timestamp"] = pd.to_datetime(
        df["timestamp"],
        utc=True
    )

    df = df.sort_values("timestamp")

    df["time_window"] = (
        df["timestamp"].dt.floor("10s")
    )

    activity = (
        df.groupby("time_window")
        .size()
        .reset_index(name="events")
    )

    left, right = st.columns([2, 1])

    with left:
        st.subheader("File Activity Over Time")

        fig = px.line(
            activity,
            x="time_window",
            y="events",
            markers=True,
            labels={
                "time_window": "Time (UTC)",
                "events": "Events per 10 seconds"
            }
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    with right:
        st.subheader("Event Distribution")

        distribution = pd.DataFrame(
            list(counts.items()),
            columns=["event_type", "count"]
        )

        fig = px.pie(
            distribution,
            names="event_type",
            values="count",
            hole=0.5
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    st.divider()

    st.subheader("Recent Security Events")

    st.caption(
        "Activity chart and table use the latest "
        "1,000 events. Summary metrics use all records."
    )

    columns = [
        "timestamp",
        "host",
        "event_type",
        "file_path",
        "extension",
        "process_name",
        "pid"
    ]

    st.dataframe(
        df.sort_values(
            "timestamp",
            ascending=False
        )[columns],
        use_container_width=True,
        hide_index=True
    )


render_dashboard()