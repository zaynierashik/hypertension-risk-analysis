from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="Hypertension Data Dashboard",
    layout="wide"
)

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

# dashboard
st.subheader("hypertension population dashboard")

st.info(
    """
    **important:** this application is an educational and exploratory data tool. it is not a medical diagnostic tool, does not predict individual patient risk and should not replace clinical judgement.
    """
)

overview_tab, exploration_tab = st.tabs(
    ["data overview", "interactive visualisation"]
)

# overview
with overview_tab:
    st.subheader("data overview")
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

    col1.metric("Total records", f"{total_patients:,}")
    col2.metric("Recorded as hypertension", f"{hypertension_yes:,}")
    col3.metric("Hypertension proportion", f"{hypertension_percentage:.1f}%")
    col4.metric("Average age", f"{average_age:.1f} years")

    st.divider()

    # demographics
    st.subheader("patient demographics")
    st.write("gender distribution")

    gender_counts = (df["Gender"].value_counts().reset_index())

    gender_counts.columns = ["Gender", "Number of records"]
    gender_fig = px.pie(
            gender_counts,
            names="Gender",
            values="Number of records",
            title="Patient Records by Gender",
            hole=0.5
        )

    gender_fig.update_layout(
            template="plotly_white"
        )

    st.plotly_chart(gender_fig, use_container_width=True)

    gender_counts = df["Gender"].value_counts()

    total_patients = len(df)

    male_count = gender_counts.get("Male", 0)
    female_count = gender_counts.get("Female", 0)

    male_percentage = (male_count / total_patients) * 100
    female_percentage = (female_count / total_patients) * 100

    st.write(
        f"Out of {total_patients} patients, there are "
        f"{male_count} male patients ({male_percentage:.2f}%) "
        f"and {female_count} female patients ({female_percentage:.2f}%)."
    )

    st.divider()

    # ----------------------------------------------
    # HYPERTENSION DISTRIBUTION
    # ----------------------------------------------

    st.subheader("Recorded Hypertension Distribution")

    col1, col2 = st.columns(2)

    with col1:

        htn_counts = (
            df["Hypertension"]
            .value_counts()
            .reindex(["Yes", "No"], fill_value=0)
            .reset_index()
        )

        htn_counts.columns = [
            "Hypertension",
            "Number of records"
        ]

        htn_fig = px.bar(
            htn_counts,
            x="Hypertension",
            y="Number of records",
            color="Hypertension",
            text="Number of records",
            title="Records by Hypertension Label"
        )

        htn_fig.update_layout(
            template="plotly_white",
            showlegend=False
        )

        st.plotly_chart(htn_fig, use_container_width=True)

    with col2:

        bp_counts = (
            df["BP_Category"]
            .value_counts()
            .reset_index()
        )

        bp_counts.columns = [
            "Blood pressure category",
            "Number of records"
        ]

        bp_fig = px.bar(
            bp_counts,
            x="Blood pressure category",
            y="Number of records",
            text="Number of records",
            title="Records by Blood Pressure Category"
        )

        bp_fig.update_layout(
            template="plotly_white",
            xaxis_title="Blood pressure category",
            showlegend=False
        )

        st.plotly_chart(bp_fig, use_container_width=True)

    st.caption(
        "These charts describe the labels already present in the "
        "dataset. They are not independent clinical assessments."
    )

    st.divider()

    # ----------------------------------------------
    # DATA QUALITY INFORMATION
    # ----------------------------------------------

    st.subheader("Data Quality and Preprocessing")

    st.write(
        """
        The dataset was reviewed and cleaned before being used
        in this dashboard. The following decisions were made:
        """
    )

    # Create a data quality report
    quality_report = pd.DataFrame({
        "Column": df.columns,
        "Missing values": df.isna().sum().values
    })

    # Count Unknown values in categorical columns
    categorical_columns = df.select_dtypes(
        include=["object", "string"]
    ).columns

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

    quality_report = quality_report[
        (quality_report["Missing values"] > 0)
        | (quality_report["Recorded as Unknown"] > 0)
    ]

    st.dataframe(
        quality_report,
        use_container_width=True,
        hide_index=True
    )

    st.markdown(
        """
        **Preprocessing decisions**

        - Missing categorical responses were labelled as
          `Unknown` rather than assuming a response.
        - Missing numerical measurements were retained as
          missing values. Mean or median values were not inserted.
        - Categorical text was standardised to improve consistency.
        - No exact duplicate records were identified.
        - Original blood pressure measurements and classification
          labels were retained.

        These decisions help preserve the recorded information
        and make unavailable data visible during exploration.
        """
    )

    st.warning(
        """
        **Data limitation:** The existing hypertension labels and
        blood pressure classifications have been retained as
        supplied. Their definitions should be considered when
        interpreting comparisons. The dataset may not represent
        all patients in a wider clinical population.
        """
    )


# ==================================================
# SECTION 2: INTERACTIVE VISUALISATION
# ==================================================

with exploration_tab:

    st.header("Interactive Visualisation")

    st.write(
        """
        Use the filters to explore selected groups of records.
        The charts update according to the selected population.
        """
    )

    # ----------------------------------------------
    # SIDEBAR FILTERS
    # ----------------------------------------------

    st.sidebar.header("Explore the Dataset")

    st.sidebar.write(
        "Select the characteristics you want to investigate."
    )

    # Age filter
    min_age = float(df["Age"].min())
    max_age = float(df["Age"].max())

    selected_age = st.sidebar.slider(
        "Select age range",
        min_value=min_age,
        max_value=max_age,
        value=(min_age, max_age)
    )

    # Gender filter
    gender_options = sorted(
        df["Gender"].dropna().unique().tolist()
    )

    selected_gender = st.sidebar.multiselect(
        "Gender",
        options=gender_options,
        default=gender_options
    )

    # Smoking filter
    smoking_options = sorted(
        df["Smoking_Status"].dropna().unique().tolist()
    )

    selected_smoking = st.sidebar.multiselect(
        "Smoking status",
        options=smoking_options,
        default=smoking_options
    )

    # Physical activity filter
    activity_options = sorted(
        df["Physical_Activity"].dropna().unique().tolist()
    )

    selected_activity = st.sidebar.multiselect(
        "Physical activity",
        options=activity_options,
        default=activity_options
    )

    # Family history filter
    family_options = sorted(
        df["Family_History_HTN"].dropna().unique().tolist()
    )

    selected_family = st.sidebar.multiselect(
        "Family history of hypertension",
        options=family_options,
        default=family_options
    )

    # ----------------------------------------------
    # APPLY FILTERS
    # ----------------------------------------------

    filtered_df = df[
        (df["Age"] >= selected_age[0])
        & (df["Age"] <= selected_age[1])
        & (df["Gender"].isin(selected_gender))
        & (df["Smoking_Status"].isin(selected_smoking))
        & (df["Physical_Activity"].isin(selected_activity))
        & (df["Family_History_HTN"].isin(selected_family))
    ].copy()

    st.subheader("Selected Population")

    if filtered_df.empty:

        st.warning(
            "No records match the selected filters. "
            "Please change your filter selections."
        )

    else:

        # ------------------------------------------
        # FILTERED POPULATION METRICS
        # ------------------------------------------

        filtered_total = len(filtered_df)

        filtered_yes = (
            filtered_df["Hypertension"] == "Yes"
        ).sum()

        filtered_percentage = (
            filtered_yes / filtered_total * 100
        )

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Records selected",
            f"{filtered_total:,}"
        )

        col2.metric(
            "Recorded as hypertension",
            f"{filtered_yes:,}"
        )

        col3.metric(
            "Hypertension proportion",
            f"{filtered_percentage:.1f}%"
        )

        st.divider()

        # ------------------------------------------
        # CHART 1: HYPERTENSION BY CATEGORICAL GROUP
        # ------------------------------------------

        st.subheader(
            "Explore Hypertension Across Groups"
        )

        categorical_choices = [
            "Gender",
            "Salt_Intake",
            "Physical_Activity",
            "Alcohol_Consumption",
            "Smoking_Status",
            "Stress_Level",
            "Family_History_HTN"
        ]

        selected_category = st.selectbox(
            "Choose a characteristic to compare:",
            categorical_choices
        )

        # Calculate the number of records and
        # hypertension-labelled records in each group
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

        category_summary["Hypertension Proportion"] = (
            category_summary["Hypertension_Yes"]
            / category_summary["Total_Records"]
        )

        category_fig = px.bar(
            category_summary,
            x=selected_category,
            y="Hypertension Proportion",
            text="Total_Records",
            title=(
                "Proportion of Records Labelled "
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

        st.plotly_chart(
            category_fig,
            use_container_width=True
        )

        st.caption(
            "The number shown above each bar is the total number "
            "of records in that group. The bar height represents "
            "the proportion labelled 'Yes' within that group."
        )

        st.dataframe(
            category_summary,
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        # ------------------------------------------
        # CHART 2: NUMERICAL VARIABLE DISTRIBUTION
        # ------------------------------------------

        st.subheader(
            "Explore Numerical Characteristics"
        )

        numerical_choices = [
            "Age",
            "BMI",
            "Waist_Circumference_cm",
            "Sleep_Hours",
            "Creatinine_mg_dL",
            "Fasting_Glucose_mg_dL",
            "Cholesterol_mg_dL"
        ]

        selected_numeric = st.selectbox(
            "Choose a numerical variable:",
            numerical_choices
        )

        numeric_data = filtered_df[
            [selected_numeric, "Hypertension"]
        ].dropna(subset=[selected_numeric])

        numeric_fig = px.histogram(
            numeric_data,
            x=selected_numeric,
            color="Hypertension",
            barmode="overlay",
            opacity=0.65,
            marginal="box",
            title=(
                f"Distribution of {selected_numeric} "
                "by Hypertension Label"
            ),
            labels={
                selected_numeric: selected_numeric,
                "Hypertension": "Recorded hypertension label"
            }
        )

        numeric_fig.update_layout(
            template="plotly_white",
            yaxis_title="Number of records"
        )

        st.plotly_chart(
            numeric_fig,
            use_container_width=True
        )

        st.caption(
            "This chart compares the distribution of the selected "
            "measurement between records labelled Yes and No. "
            "Missing measurements are not included in this chart."
        )

        # ------------------------------------------
        # CHART 3: AGE AND BMI RELATIONSHIP
        # ------------------------------------------

        st.subheader("Age and BMI Comparison")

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

        scatter_fig.update_layout(
            template="plotly_white"
        )

        st.plotly_chart(
            scatter_fig,
            use_container_width=True
        )

        st.caption(
            "Each point represents one record. This chart is "
            "intended to explore patterns in the dataset and "
            "does not indicate individual clinical risk."
        )

        # ------------------------------------------
        # DISPLAY FILTERED DATA
        # ------------------------------------------

        with st.expander("View filtered dataset records"):

            st.dataframe(
                filtered_df,
                use_container_width=True,
                hide_index=True
            )

            st.write(
                f"Number of displayed records: {len(filtered_df):,}"
            )