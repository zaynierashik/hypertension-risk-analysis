import streamlit as st
import importlib
import dashboard, explorer

# reload modules when the app reruns
importlib.reload(dashboard)
importlib.reload(explorer)

# settings
st.set_page_config(
    page_icon="⚕️",
    layout="wide",
    page_title="HRAS"
)

# sidebar
st.sidebar.title("⚕️HRAS")
page = st.sidebar.radio(
    "navigation",
    [
        "dashboard",
        "explorer"
    ]
)

# loading content based on sidebar navigation selection
if page == "dashboard":
    dashboard.showDashboard()
elif page == "explorer":
    # explorer.showExplorer()
    pass