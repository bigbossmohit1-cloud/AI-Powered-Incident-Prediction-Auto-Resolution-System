import os

import requests
import streamlit as st

API_URL = os.getenv("INCIDENT_API_URL", "http://127.0.0.1:8000").rstrip("/")

st.set_page_config(page_title="Incident Prediction", page_icon="🚨", layout="wide")
st.title("AI Incident Prediction & Routing")
st.caption("Human-reviewed predictions for incident triage")

col1, col2 = st.columns([1, 1])
with col1:
    short_description = st.text_input("Short description", "VPN connection unavailable")
    description = st.text_area("Description", "Several remote users cannot connect to the corporate VPN.")

with col2:
    try:
        health = requests.get(f"{API_URL}/health", timeout=5).json()
        st.metric("Service", health.get("status", "unknown"))
        metrics = health.get("training_metrics", {})
        st.metric("Category accuracy", f"{metrics.get('category_accuracy', 0):.1%}")
        st.metric("Priority accuracy", f"{metrics.get('priority_accuracy', 0):.1%}")
    except requests.RequestException:
        st.warning("API is unavailable")

if st.button("Analyze incident", type="primary"):
    try:
        response = requests.post(f"{API_URL}/predict", json={"short_description": short_description, "description": description}, timeout=20)
        response.raise_for_status()
        prediction = response.json()["prediction"]

        c1, c2, c3 = st.columns(3)
        c1.metric("Category", prediction["category"].title(), f"{prediction['category_confidence']:.1%} confidence")
        c2.metric("Priority", prediction["priority"], prediction["priority_name"])
        c3.metric("Assignment group", prediction["assignment_group"])

        st.info(f"**Root-cause hint:** {prediction['root_cause_hint']}")
        st.warning(f"**Suggested next step:** {prediction['resolution_hint']}")
        st.caption("This is a recommendation only. A human must review and authorize any action.")
    except requests.RequestException as exc:
        st.error(f"Prediction request failed: {exc}")

st.divider()
st.subheader("Recurring incident clusters")
try:
    clusters = requests.get(f"{API_URL}/clusters", timeout=10).json()
    if clusters:
        st.dataframe(clusters, use_container_width=True, hide_index=True)
except requests.RequestException:
    st.caption("Cluster data is unavailable while the API is offline.")
