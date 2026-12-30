import os
import plotly.graph_objects as go

from datetime import datetime, timezone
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

@st.fragment(
    run_every="3s" if auto_refresh else None
)
def render_risk_dashboard():

    st.header("Behavioral Threat Analysis")

    try:

        events = fetch_data("/events?limit=1000")

        hosts = sorted({
            event["host"]
            for event in events
        })

        if "TEST-ENDPOINT" not in hosts:
            hosts.append("TEST-ENDPOINT")

        host = st.selectbox(
            "Select endpoint",
            hosts,
            key="risk_host"
        )

        response = requests.get(
            f"{API_URL}/risk/current",
            params={"host": host},
            timeout=5
        )

        response.raise_for_status()

        current = response.json()

        response = requests.get(
            f"{API_URL}/risk/history",
            params={
                "host": host,
                "limit": 100
            },
            timeout=5
        )

        response.raise_for_status()

        history = response.json()

    except (requests.RequestException, ValueError):

        st.error("Unable to retrieve risk assessments.")
        return

    if current is None:

        st.info("Waiting for behavioral assessments.")
        return

    score = current["risk_score"]
    severity = current["severity"]

    colors = {
        "NORMAL": "#22c55e",
        "SUSPICIOUS": "#eab308",
        "HIGH": "#f97316",
        "CRITICAL": "#ef4444"
    }

    assessed_at = pd.to_datetime(
        current["timestamp"],
        utc=True
    )

    age = (
        pd.Timestamp.now(tz="UTC") - assessed_at
    ).total_seconds()

    if age > 30:
        st.warning(
            "Assessment is stale. "
            "Live detection data may be unavailable."
        )

    c1, c2, c3 = st.columns(3)

    c1.metric("Risk Score", f"{score}/100")
    c2.metric("Severity", severity)
    c3.metric("Endpoint", current["host"])

    st.caption(
        f"Last assessment: {assessed_at}"
    )

    left, right = st.columns([1, 2])

    with left:

        gauge = go.Figure(
            go.Indicator(
                mode="gauge+number",
                value=score,
                title={"text": "Behavioral Risk"},
                gauge={
                    "axis": {"range": [0, 100]},
                    "bar": {
                        "color": colors[severity]
                    },
                    "steps": [
                        {
                            "range": [0, 25],
                            "color": "#14532d"
                        },
                        {
                            "range": [25, 50],
                            "color": "#713f12"
                        },
                        {
                            "range": [50, 75],
                            "color": "#7c2d12"
                        },
                        {
                            "range": [75, 100],
                            "color": "#7f1d1d"
                        }
                    ]
                }
            )
        )

        gauge.update_layout(
            height=300,
            margin=dict(
                l=20, r=20, t=50, b=20
            )
        )

        st.plotly_chart(
            gauge,
            use_container_width=True
        )

    with right:

        st.subheader("Risk History")

        if history:

            history_df = pd.DataFrame(history)

            history_df["timestamp"] = pd.to_datetime(
                history_df["timestamp"],
                utc=True
            )

            history_df = history_df.sort_values(
                "timestamp"
            )

            fig = px.line(
                history_df,
                x="timestamp",
                y="risk_score",
                markers=True
            )

            fig.update_yaxes(range=[0, 100])

            st.plotly_chart(
                fig,
                use_container_width=True
            )

    st.divider()

    st.subheader("Detection Evidence")

    indicators = current["indicators"]

    if not indicators:

        st.success(
            "No configured risk indicators triggered."
        )

    else:

        for indicator in indicators:

            st.write(
                f"**{indicator['name']}** "
                f"— +{indicator['points']} points"
            )

            st.caption(indicator["description"])

            st.progress(
                indicator["points"] / 100
            )

    st.divider()

    st.subheader("Behavioral Features")

    features = current["features"]

    st.caption(
        f"Observation window: "
        f"{features['window_seconds']} seconds"
    )

    feature_data = pd.DataFrame({
        "Feature": [
            "Created",
            "Modified",
            "Renamed",
            "Deleted",
            "Extension changes",
            "Unique files"
        ],
        "Count": [
            features["files_created"],
            features["files_modified"],
            features["files_renamed"],
            features["files_deleted"],
            features["extension_changes"],
            features["unique_files"]
        ]
    })

    fig = px.bar(
        feature_data,
        x="Feature",
        y="Count",
        color="Feature"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.subheader("Assessment History")

    if history:

        st.dataframe(
            pd.DataFrame(history)[[
                "timestamp",
                "host",
                "risk_score",
                "severity",
                "classification"
            ]],
            hide_index=True,
            use_container_width=True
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


page = st.sidebar.radio(
    "Navigation",
    [
        "Endpoint Overview",
        "Behavioral Threat Analysis"
    ]
)

if page == "Endpoint Overview":
    render_dashboard()

elif page == "Behavioral Threat Analysis":
    render_risk_dashboard()