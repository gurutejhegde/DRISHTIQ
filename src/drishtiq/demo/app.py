"""Streamlit prototype for the DRISHTIQ adaptive streaming project."""

from pathlib import Path
import sys

import pandas as pd
import plotly.express as px
import streamlit as st

# Resolve the repository root from src/drishtiq/demo/app.py.
ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from drishtiq.streaming.engine import run_stream
from drishtiq.streaming.report import save_report

st.set_page_config(
    page_title="DRISHTIQ | Viewer-Aware Streaming",
    page_icon="📺",
    layout="wide",
)

st.markdown(
    """
    <style>
    .main {background-color: #0b1020;}
    [data-testid="stMetric"] {
        background: #151d32; padding: 16px; border-radius: 12px;
        border: 1px solid #263451;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("📺 DRISHTIQ")
st.caption("VIEWER-AWARE STREAMING · PERSONALIZED QUALITY PER MEGABYTE")
st.write(
    "Explore how conventional adaptive streaming and budget-aware streaming "
    "select video quality under different network and data-budget conditions."
)

conventional_manifest = ROOT / "data" / "chunks" / "conventional" / "manifest.json"
content_manifest = ROOT / "data" / "chunks" / "content_aware" / "manifest.json"
video_path = ROOT / "data" / "raw" / "avengers_15s.mp4"

with st.sidebar:
    st.header("Simulation settings")
    manifest_choice = st.selectbox(
        "Encoded video chunks",
        ["Conventional encoding", "Content-aware encoding"],
    )
    bandwidth = st.slider(
        "Network bandwidth (kbps)", min_value=300, max_value=5000,
        value=2000, step=100,
    )
    budget_mb = st.slider(
        "Available data budget (MB)", min_value=1, max_value=20,
        value=2, step=1,
    )
    run_button = st.button("▶ Run comparison", type="primary", use_container_width=True)
    st.caption("The simulation uses the generated chunk manifest and your Member 3 streaming engine.")

manifest_path = (
    conventional_manifest
    if manifest_choice == "Conventional encoding"
    else content_manifest
)

if not manifest_path.exists():
    st.error(f"Chunk manifest not found: {manifest_path}")
    st.info(
        "Generate the manifests first by running the FFmpeg encoding pipeline "
        "from the project root."
    )
    st.stop()

if video_path.exists():
    with st.expander("Preview source video", expanded=True):
        st.video(str(video_path))
else:
    st.warning("Source video not found at data/raw/avengers_15s.mp4.")

if run_button or "comparison" not in st.session_state:
    budget_bytes = budget_mb * 1024 * 1024
    bandwidth_trace = [bandwidth] * 8
    try:
        conventional = run_stream(
            mode="conventional",
            manifest=str(manifest_path),
            bandwidth=bandwidth_trace,
            budget=budget_bytes,
        )
        budget_aware = run_stream(
            mode="budget_aware",
            manifest=str(manifest_path),
            bandwidth=bandwidth_trace,
            budget=budget_bytes,
        )
        st.session_state["comparison"] = {
            "conventional": conventional,
            "budget_aware": budget_aware,
        }
        st.session_state["manifest_choice"] = manifest_choice
    except Exception as exc:
        st.exception(exc)
        st.stop()

results = st.session_state["comparison"]
conventional = results["conventional"]
budget_aware = results["budget_aware"]

st.subheader("Performance overview")
metric_cols = st.columns(4)
metric_cols[0].metric(
    "Conventional data used",
    f"{conventional['total_downloaded_bytes'] / (1024 * 1024):.2f} MB",
)
metric_cols[1].metric(
    "Budget-aware data used",
    f"{budget_aware['total_downloaded_bytes'] / (1024 * 1024):.2f} MB",
)
metric_cols[2].metric(
    "Conventional chunks",
    f"{conventional['downloaded_chunks']}/{conventional['total_chunks']}",
)
metric_cols[3].metric(
    "Budget-aware chunks",
    f"{budget_aware['downloaded_chunks']}/{budget_aware['total_chunks']}",
)

comparison_df = pd.DataFrame(
    [
        {
            "Mode": "Conventional",
            "Data used (MB)": conventional["total_downloaded_bytes"] / (1024 * 1024),
            "Chunks downloaded": conventional["downloaded_chunks"],
            "Total stalls (s)": conventional["total_stall_s"],
            "Average buffer (s)": conventional["average_buffer_s"],
        },
        {
            "Mode": "Budget-aware",
            "Data used (MB)": budget_aware["total_downloaded_bytes"] / (1024 * 1024),
            "Chunks downloaded": budget_aware["downloaded_chunks"],
            "Total stalls (s)": budget_aware["total_stall_s"],
            "Average buffer (s)": budget_aware["average_buffer_s"],
        },
    ]
)

left, right = st.columns(2)
with left:
    st.subheader("Data usage comparison")
    fig = px.bar(
        comparison_df, x="Mode", y="Data used (MB)", color="Mode",
        text_auto=".2f",
    )
    fig.update_layout(template="plotly_dark", showlegend=False)
    st.plotly_chart(fig, use_container_width=True)
with right:
    st.subheader("Downloaded chunks")
    fig = px.bar(
        comparison_df, x="Mode", y="Chunks downloaded", color="Mode",
        text_auto=True,
    )
    fig.update_layout(template="plotly_dark", showlegend=False)
    st.plotly_chart(fig, use_container_width=True)

st.subheader("Chunk-by-chunk quality selection")
log_rows = []
for mode_name, result in [
    ("Conventional", conventional),
    ("Budget-aware", budget_aware),
]:
    for item in result["logs"]:
        log_rows.append(
            {
                "Mode": mode_name,
                "Chunk": item.get("chunk_index"),
                "Status": item.get("status"),
                "Quality": item.get("rendition", "—"),
                "Bitrate (kbps)": item.get("bitrate_kbps"),
                "Size (bytes)": item.get("size_bytes"),
                "SSIM": item.get("ssim"),
                "Download time (s)": item.get("download_time_s"),
                "Buffer (s)": item.get("buffer_s"),
                "Stall (s)": item.get("stall_s"),
            }
        )

logs_df = pd.DataFrame(log_rows)
st.dataframe(logs_df, use_container_width=True, hide_index=True)

st.subheader("Quality and data usage per chunk")
downloaded_df = logs_df[logs_df["Status"] == "downloaded"].copy()
if not downloaded_df.empty:
    quality_tab, size_tab = st.tabs(["SSIM", "Chunk size"])
    with quality_tab:
        fig = px.line(
            downloaded_df, x="Chunk", y="SSIM", color="Mode",
            markers=True, title="SSIM by chunk",
        )
        fig.update_layout(template="plotly_dark")
        st.plotly_chart(fig, use_container_width=True)
    with size_tab:
        fig = px.bar(
            downloaded_df, x="Chunk", y="Size (bytes)", color="Mode",
            barmode="group", title="Downloaded bytes by chunk",
        )
        fig.update_layout(template="plotly_dark")
        st.plotly_chart(fig, use_container_width=True)

st.subheader("Download reports")
download_col1, download_col2 = st.columns(2)
for col, mode_name, result in [
    (download_col1, "conventional", conventional),
    (download_col2, "budget_aware", budget_aware),
]:
    with col:
        json_path, csv_path = save_report(
            result, ROOT / "reports" / "prototype"
        )
        st.download_button(
            f"Download {mode_name} JSON",
            data=json_path.read_bytes(),
            file_name=f"{mode_name}_report.json",
            mime="application/json",
            key=f"{mode_name}_json",
        )
        st.download_button(
            f"Download {mode_name} CSV",
            data=csv_path.read_bytes(),
            file_name=f"{mode_name}_report.csv",
            mime="text/csv",
            key=f"{mode_name}_csv",
        )

st.caption(
    "Prototype note: this dashboard visualizes the project's current offline "
    "streaming simulation. It does not yet serve a live adaptive HLS/DASH stream."
)
