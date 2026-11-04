import streamlit as st
import pandas as pd
import plotly.express as px

def showDashboard():
    st.header("dashboard")
    st.caption("explore the patient population, demographic characteristics and hypertension prevalence.")
    
    st.divider()

    # upload dataset
    uploaded_file = st.file_uploader("", type=["csv"])

    if uploaded_file is None:
        st.info("please upload your dataset to view the dashboard.")
        return

    df = pd.read_csv(uploaded_file)

    # summary metrics
    col1, col2, col3 = st.columns(3)

    col1.metric("total patients", len(df))
    col2.metric("total variables", len(df.columns))
    col3.metric("missing values", int(df.isna().sum().sum()))

    st.divider()

    st.write("dataset preview")
    st.dataframe(df.head(5), use_container_width=True)

    st.divider()
    
    st.write("data distribution")
    numeric_columns = df.select_dtypes(include="number").columns.tolist()

    if numeric_columns:
        selected = st.selectbox("select variable", numeric_columns)

        fig = px.histogram(
            df,
            x=selected,
            title=f"distribution of {selected}"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )