
import streamlit as st
import psutil
import pandas as pd
from datetime import datetime

st.set_page_config(page_title="Smart System Monitor", layout="wide")

st.title("💻 Smart CPU & RAM Monitor")
st.write("Real-Time System Performance Dashboard")

if "history" not in st.session_state:
    st.session_state.history = []


if "monitoring" not in st.session_state:
    st.session_state.monitoring = True

col1, col2 = st.columns(2)

with col1:
    if st.button("▶ Start Monitoring"):
        st.session_state.monitoring = True

with col2:
    if st.button("⏹ Stop Monitoring"):
        st.session_state.monitoring = False

if st.session_state.monitoring:
    refresh_rate = "2s"
else:
    refresh_rate = None


@st.fragment(run_every=refresh_rate)
def live_monitor():

    cpu = psutil.cpu_percent(interval=None)
    ram = psutil.virtual_memory()
    disk = psutil.disk_usage("/")

    st.subheader("System Performance")

    c1, c2, c3 = st.columns(3)

    c1.metric("CPU Usage", f"{cpu}%")
    c2.metric("RAM Usage", f"{ram.percent}%")
    c3.metric("Disk Usage", f"{disk.percent}%")

    c4, c5 = st.columns(2)

    c4.metric("RAM Used", f"{ram.used / (1024**3):.2f} GB")
    c5.metric("Disk Used", f"{disk.used / (1024**3):.2f} GB")

    st.subheader("📊 Live Performance Graph")

    st.session_state.history.append({
        "Time": datetime.now(),
        "CPU": cpu,
        "RAM": ram.percent
    })

    st.session_state.history = st.session_state.history[-30:]

    df = pd.DataFrame(st.session_state.history)
    df = df.set_index("Time")

    st.line_chart(df[["CPU", "RAM"]])

    st.subheader("🖥️ Running Process Monitor")

    processes = []

    for proc in psutil.process_iter(["pid", "name"]):
        try:
            processes.append({
                "PID": proc.info["pid"],
                "Process Name": proc.info["name"],
                "CPU (%)": proc.cpu_percent(),
                "RAM (MB)": round(
                    proc.memory_info().rss / (1024 * 1024), 2
                )
            })
        except (psutil.NoSuchProcess,
                psutil.AccessDenied,
                psutil.ZombieProcess):
            pass

    process_df = pd.DataFrame(processes)

    if not process_df.empty:
        process_df = process_df.sort_values(
            by="RAM (MB)", ascending=False
        )

        st.dataframe(
            process_df.head(15),
            use_container_width=True,
            hide_index=True
        )

    if cpu > 80 or ram.percent > 80:
        st.warning("⚠️ High system resource usage!")
    else:
        st.success("System performance is normal.")


live_monitor()
