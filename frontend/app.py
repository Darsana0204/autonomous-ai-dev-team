
import sys
from pathlib import Path

import streamlit as st
import pandas as pd
import plotly.express as px
import joblib

# --------------------------------------------------
# PROJECT PATHS
# --------------------------------------------------

ROOT_DIR = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(ROOT_DIR))

DATA_PATH = ROOT_DIR / "ml_project" / "data" / "house_prices.csv"
MODEL_PATH = ROOT_DIR / "ml_project" / "models" / "house_price_model.pkl"


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="AI Development & ML Studio",
    page_icon="🤖",
    layout="wide"
)


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "prediction_history" not in st.session_state:
    st.session_state.prediction_history = []

if "workflow_result" not in st.session_state:
    st.session_state.workflow_result = None


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

st.sidebar.title("🤖 AI Development Studio")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Autonomous AI Developer",
        "House Price Predictor"
    ]
)


# --------------------------------------------------
# DASHBOARD
# --------------------------------------------------

if page == "Dashboard":

    st.title("AI Development & ML Studio")

    st.write(
        "Welcome! Manage your autonomous AI development "
        "team and house price prediction application."
    )

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Autonomous AI Developer")
        st.write(
            "Generate software applications using "
            "specialised AI agents and LangGraph."
        )
        st.info("Planner → Architect → Developer → Tester → Reviewer")

    with col2:
        st.subheader("House Price Prediction")
        st.write(
            "Predict property prices using your trained "
            "Linear Regression model."
        )
        st.info("Machine Learning + Scikit-learn")

    st.divider()

    st.subheader("Project Components")

    c1, c2, c3 = st.columns(3)

    c1.metric("AI Projects", "2")
    c2.metric("AI Model", "Qwen 2.5 Coder")
    c3.metric("ML Algorithm", "Linear Regression")


# --------------------------------------------------
# AUTONOMOUS AI DEVELOPER
# --------------------------------------------------

elif page == "Autonomous AI Developer":

    st.title("🤖 Autonomous AI Development Team")

    st.write(
        "Enter your software requirements. "
        "Your AI development workflow will process them."
    )

    requirement = st.text_area(
        "Project Requirements",
        height=180,
        placeholder=(
            "Example: Build an e-commerce REST API using FastAPI "
            "with user authentication, product management, "
            "shopping cart and order checkout."
        )
    )

    if st.button("Start AI Development", type="primary"):

        if not requirement.strip():
            st.warning("Please enter project requirements.")

        else:
            try:
                from workflow import app as ai_workflow

                with st.spinner(
                    "AI agents are developing your application. "
                    "This may take several minutes..."
                ):

                    result = ai_workflow.invoke({
                        "requirement": requirement
                    })

                st.session_state.workflow_result = result

                st.success("AI workflow completed!")

            except Exception as error:
                st.error(f"Workflow failed: {error}")

    result = st.session_state.workflow_result

    if result:

        st.divider()
        st.subheader("Development Results")

        with st.expander("📋 Project Plan", expanded=True):
            st.code(result.get("project_plan", "Not available"))

        with st.expander("🏗️ Software Architecture"):
            st.code(result.get("architecture", "Not available"))

        with st.expander("💻 Generated Application Code"):
            st.code(
                result.get("developer_code", "Not available"),
                language="python"
            )

        with st.expander("🧪 Generated Tests"):
            st.code(
                result.get("test_code", "Not available"),
                language="python"
            )

        with st.expander("🔍 Validation Results"):
            st.code(
                result.get("validation_result", "Not available")
            )

        with st.expander("📝 Code Review"):
            st.code(result.get("review", "Not available"))


# --------------------------------------------------
# HOUSE PRICE PREDICTOR
# --------------------------------------------------

elif page == "House Price Predictor":

    st.title("🏠 House Price Prediction")

    st.write(
        "Enter the property details to estimate its price."
    )

    if not MODEL_PATH.exists():
        st.error(
            "Trained model not found. "
            "Please check ml_project/models/."
        )
        st.stop()

    model = joblib.load(MODEL_PATH)

    with st.form("house_prediction_form"):

        st.subheader("Property Details")

        col1, col2 = st.columns(2)

        with col1:
            area = st.number_input(
                "Area (sq. ft.)",
                min_value=100,
                value=1500
            )

            bedrooms = st.number_input(
                "Bedrooms",
                min_value=1,
                value=3
            )

            bathrooms = st.number_input(
                "Bathrooms",
                min_value=1,
                value=2
            )

        with col2:
            age = st.number_input(
                "Property Age (years)",
                min_value=0,
                value=5
            )

            location_score = st.slider(
                "Location Score",
                min_value=1,
                max_value=10,
                value=7
            )

        submitted = st.form_submit_button(
            "Predict House Price",
            type="primary"
        )

    if submitted:

        input_data = pd.DataFrame([{
            "area": area,
            "bedrooms": bedrooms,
            "bathrooms": bathrooms,
            "age": age,
            "location_score": location_score
        }])

        prediction = model.predict(input_data)[0]

        st.success(
            f"Estimated House Price: ₹{prediction:,.2f}"
        )

        st.session_state.prediction_history.append({
            "Area": area,
            "Bedrooms": bedrooms,
            "Bathrooms": bathrooms,
            "Age": age,
            "Location Score": location_score,
            "Predicted Price": round(prediction, 2)
        })

    st.divider()

    st.subheader("Dataset Overview")

    if DATA_PATH.exists():

        data = pd.read_csv(DATA_PATH)

        c1, c2, c3 = st.columns(3)

        c1.metric("Total Records", len(data))
        c2.metric("Average Price", f"₹{data['price'].mean():,.0f}")
        c3.metric("Average Area", f"{data['area'].mean():,.0f} sq.ft.")

        fig = px.scatter(
            data,
            x="area",
            y="price",
            title="House Area vs Price",
            labels={
                "area": "Area (sq. ft.)",
                "price": "Price (₹)"
            }
        )

        st.plotly_chart(fig, use_container_width=True)

        with st.expander("View Dataset"):
            st.dataframe(data, use_container_width=True)

    st.divider()

    st.subheader("Prediction History")

    if st.session_state.prediction_history:

        history = pd.DataFrame(
            st.session_state.prediction_history
        )

        st.dataframe(history, use_container_width=True)

    else:
        st.info("No predictions made in this session yet.")
