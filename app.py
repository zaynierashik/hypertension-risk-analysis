from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Hypertension Data Dashboard", layout="wide")

# load cleaned dataset
@st.cache_data
def load_data():
    possible_paths = [
        Path("data/processed/preprocessed_data.csv"),
        Path("../data/processed/preprocessed_data.csv"),
        Path("preprocessed_data.csv")
    ]

    for path in possible_paths:
        if path.exists():
            return pd.read_csv(path)

    return None

df = load_data()

# check whether the dataset was loaded
if df is None:
    st.error(
        "Processed dataset not found. "
        "Please check the data/processed folder."
    )
    st.stop()

# check required dataset columns
required_columns = [
    "Age",
    "Gender",
    "BMI",
    "Smoking_Status",
    "Physical_Activity",
    "Family_History_HTN",
    "Hypertension",
    "BP_Category",
    "Salt_Intake",
    "Alcohol_Consumption",
    "Stress_Level",
    "Sleep_Hours",
    "Waist_Circumference_cm",
    "Creatinine_mg_dL",
    "Fasting_Glucose_mg_dL",
    "Cholesterol_mg_dL",
    "Systolic_BP_mmHg",
    "Diastolic_BP_mmHg"
]

missing_columns = [
    column for column in required_columns
    if column not in df.columns
]

if missing_columns:
    st.error(f"The dataset is missing required columns: {missing_columns}")
    st.stop()

# dashboard
st.subheader("hypertension population dashboard")

st.info("**important:** this application is an educational and exploratory data tool. it is not a medical diagnostic tool, does not predict individual patient risk and should not replace clinical judgement.")

overview_tab, exploration_tab = st.tabs(
    ["data overview", "interactive visualisation"]
)

# overview section
with overview_tab:
    st.write("this section summarises the dataset and describes the characteristics of the recorded patient population.")

    # metrics
    total_patients = len(df)

    hypertension_yes = (df["Hypertension"] == "Yes").sum()
    hypertension_no = (df["Hypertension"] == "No").sum()

    hypertension_percentage = ( hypertension_yes / total_patients * 100 if total_patients > 0 else 0 )

    average_age = df["Age"].mean()
    minimum_age = df["Age"].min()
    maximum_age = df["Age"].max()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Records", f"{total_patients:,}")
    col2.metric("Recorded as Hypertension", f"{hypertension_yes:,}")
    col3.metric("Hypertension Proportion", f"{hypertension_percentage:.1f}%")
    col4.metric("Average Age", f"{average_age:.1f} years")

    st.divider()

    # demographics
    st.markdown("##### patient demographics")
    st.write("gender distribution")

    gender_counts = (df["Gender"].value_counts().reset_index())

    gender_counts.columns = ["Gender", "Number of records"]
    gender_fig = px.pie(
        gender_counts,
        names="Gender",
        values="Number of records",
        # title="Patient Records by Gender",
        hole=0.5
    )

    gender_fig.update_layout(template="plotly_white")

    st.plotly_chart(gender_fig, use_container_width=True)

    gender_counts = df["Gender"].value_counts()
    total_patients = len(df)

    male_count = gender_counts.get("Male", 0)
    female_count = gender_counts.get("Female", 0)

    male_percentage = (male_count / total_patients) * 100
    female_percentage = (female_count / total_patients) * 100

    st.write(f"out of {total_patients} patients, there are {male_count} male patients ({male_percentage:.2f}%) and {female_count} female patients ({female_percentage:.2f}%).")

    st.divider()

    # hypertension distribution
    st.markdown("##### recorded hypertension distribution")

    # records by hypertension label
    htn_counts = (df["Hypertension"].value_counts().reindex(["Yes", "No"], fill_value=0).reset_index())
    htn_counts.columns = ["Hypertension", "Number of records"]

    htn_fig = px.bar(
        htn_counts,
        x="Hypertension",
        y="Number of records",
        color="Hypertension",
        text="Number of records",
        title="records by hypertension label")

    htn_fig.update_layout(template="plotly_white", showlegend=False)
    st.plotly_chart(htn_fig, use_container_width=True)

    # records by blood pressure category
    bp_counts = (df["BP_Category"].value_counts().reset_index())
    bp_counts.columns = ["Blood pressure category", "Number of records"]

    bp_fig = px.bar(
        bp_counts,
        x="Blood pressure category",
        y="Number of records",
        text="Number of records",
        title="records by blood pressure category"
    )

    bp_fig.update_layout(template="plotly_white", xaxis_title="Blood pressure category", showlegend=False)
    st.plotly_chart(bp_fig, use_container_width=True)
    
    st.divider()

    # data quality information
    st.markdown("##### data quality and preprocessing")

    st.write("the dataset was reviewed and cleaned before being used in this dashboard. the following decisions were made:")

    # create a data quality report
    quality_report = pd.DataFrame({
        "Column": df.columns,
        "Missing Values": df.isna().sum().values
    })

    # count Unknown values in categorical columns
    categorical_columns = df.select_dtypes(include=["object", "string"]).columns

    unknown_counts = []
    for column in df.columns:
        if column in categorical_columns:
            unknown_count = (
                df[column].astype(str).str.strip().str.lower()
                == "unknown"
            ).sum()
        else:
            unknown_count = 0

        unknown_counts.append(unknown_count)

    quality_report["Recorded as Unknown"] = unknown_counts
    quality_report = quality_report[(quality_report["Missing Values"] > 0) | (quality_report["Recorded as Unknown"] > 0)]

    st.dataframe(quality_report, use_container_width=True, hide_index=True)

    st.markdown(
        """
        **preprocessing decisions**

        - missing categorical responses were labelled as ***Unknown*** rather than assuming a response.
        - missing numerical measurements were retained as missing values. mean or median values were not inserted.
        - categorical text was standardised to improve consistency.
        - no exact duplicate records were identified.
        - original blood pressure measurements and classification labels were retained.

        these decisions help preserve the recorded information and make unavailable data visible during exploration.
        """
    )

    st.warning("**data limitation:** the existing hypertension labels and blood pressure classifications have been retained as supplied. their definitions should be considered when interpreting comparisons. the dataset may not represent all patients in a wider clinical population.")

# visualisation section
with exploration_tab:
    st.write("use the filters to explore selected groups of records. the charts update according to the selected population.")

    # sidebar filter
    st.sidebar.header("explore the dataset")
    st.sidebar.write("select the characteristics you want to investigate.")

    # age filter
    min_age = float(df["Age"].min())
    max_age = float(df["Age"].max())

    selected_age = st.sidebar.slider(
        "select age range",
        min_value=min_age,
        max_value=max_age,
        value=(min_age, max_age)
    )

    # gender filter
    gender_options = sorted(df["Gender"].dropna().unique().tolist())
    selected_gender = st.sidebar.multiselect("gender", options=gender_options, default=gender_options)

    # smoking filter
    smoking_options = sorted(df["Smoking_Status"].dropna().unique().tolist())
    selected_smoking = st.sidebar.multiselect("smoking status", options=smoking_options, default=smoking_options)

    # physical activity filter
    activity_options = sorted(df["Physical_Activity"].dropna().unique().tolist())
    selected_activity = st.sidebar.multiselect("physical activity", options=activity_options, default=activity_options)

    # Family history filter
    family_options = sorted(df["Family_History_HTN"].dropna().unique().tolist())
    selected_family = st.sidebar.multiselect("family history of hypertension", options=family_options, default=family_options)

    # apply filter
    filtered_df = df[
        (df["Age"] >= selected_age[0])
        & (df["Age"] <= selected_age[1])
        & (df["Gender"].isin(selected_gender))
        & (df["Smoking_Status"].isin(selected_smoking))
        & (df["Physical_Activity"].isin(selected_activity))
        & (df["Family_History_HTN"].isin(selected_family))
    ].copy()

    st.markdown("##### selected population")

    if filtered_df.empty:
        st.warning("no records match the selected filters. please change your filter selections.")
    else:
        # filtered population metrics
        filtered_total = len(filtered_df)

        filtered_yes = (filtered_df["Hypertension"] == "Yes").sum()
        filtered_percentage = (filtered_yes / filtered_total * 100)

        col1, col2, col3 = st.columns(3)

        col1.metric("Records Selected", f"{filtered_total:,}")
        col2.metric("Recorded as Hypertension", f"{filtered_yes:,}")
        col3.metric("Hypertension Proportion", f"{filtered_percentage:.1f}%")

        st.divider()

        # hypertension by categorical group
        st.markdown("##### explore hypertension across groups")

        categorical_choices = [
            "Gender",
            "Salt_Intake",
            "Physical_Activity",
            "Alcohol_Consumption",
            "Smoking_Status",
            "Stress_Level",
            "Family_History_HTN"
        ]

        selected_category = st.selectbox("choose a characteristic to compare:", categorical_choices)

        # calculate the number of records and hypertension-labelled records in each group
        category_summary = (
            filtered_df
            .groupby(selected_category, dropna=False)
            .agg(
                Total_Records=("Hypertension", "size"),
                Hypertension_Yes=(
                    "Hypertension",
                    lambda values: (values == "Yes").sum()
                )
            )
            .reset_index()
        )

        category_summary["Hypertension Proportion"] = (category_summary["Hypertension_Yes"] / category_summary["Total_Records"])

        category_fig = px.bar(
            category_summary,
            x=selected_category,
            y="Hypertension Proportion",
            text="Total_Records",
            title=(
                "proportion of records labelled "
                f"with Hypertension by {selected_category}"
            ),
            labels={
                "Hypertension Proportion":
                    "Proportion labelled hypertension",
                selected_category: selected_category
            }
        )

        category_fig.update_layout(
            template="plotly_white",
            yaxis_tickformat=".0%",
            yaxis_title="Proportion of records",
            xaxis_title=selected_category
        )

        st.plotly_chart(category_fig, use_container_width=True)
        st.caption("the number shown above each bar is the total number of records in that group. the bar height represents the proportion labelled 'Yes' within that group.")
        st.dataframe(category_summary, use_container_width=True, hide_index=True)

        st.divider()

        # numerical variable distribution
        st.markdown("##### explore numerical characteristics")

        numerical_choices = [
            "Age",
            "BMI",
            "Waist_Circumference_cm",
            "Sleep_Hours",
            "Creatinine_mg_dL",
            "Fasting_Glucose_mg_dL",
            "Cholesterol_mg_dL",
            "Systolic_BP_mmHg",
            "Diastolic_BP_mmHg"
        ]

        # include pulse pressure if it exists in the processed dataset
        if "Pulse_Pressure_mmHg" in df.columns:
            numerical_choices.append("Pulse_Pressure_mmHg")

        selected_numeric = st.selectbox("choose a numerical variable:", numerical_choices)
        numeric_data = filtered_df[[selected_numeric, "Hypertension"]].dropna(subset=[selected_numeric])

        numeric_fig = px.histogram(
            numeric_data,
            x=selected_numeric,
            color="Hypertension",
            barmode="overlay",
            opacity=0.65,
            marginal="box",
            title=(
                f"distribution of {selected_numeric} "
                "by Hypertension Label"
            ),
            labels={
                selected_numeric: selected_numeric,
                "Hypertension": "Recorded hypertension label"
            }
        )

        numeric_fig.update_layout(template="plotly_white", yaxis_title="Number of records")
        st.plotly_chart(numeric_fig, use_container_width=True)

        st.caption("this chart compares the distribution of the selected measurement between records labelled Yes and No. missing measurements are not included in this chart.")

        # age and bmi relationship
        st.markdown("##### age and BMI comparison")

        scatter_data = filtered_df.dropna(
            subset=["Age", "BMI"]
        )

        scatter_fig = px.scatter(
            scatter_data,
            x="Age",
            y="BMI",
            color="Hypertension",
            opacity=0.6,
            title="Age and BMI by Hypertension Label",
            labels={
                "Age": "Age (years)",
                "BMI": "Body Mass Index",
                "Hypertension": "Recorded hypertension label"
            }
        )

        scatter_fig.update_layout(template="plotly_white")
        st.plotly_chart(scatter_fig, use_container_width=True)

        st.caption("each point represents one record. this chart is intended to explore patterns in the dataset and does not indicate individual clinical risk.")

        # filtered data
        with st.expander("view filtered dataset records"):
            st.dataframe(filtered_df, use_container_width=True, hide_index=True)
            st.write(f"Number of displayed records: {len(filtered_df):,}")