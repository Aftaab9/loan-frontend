# app.py  (Streamlit frontend on Render)

import streamlit as st
import requests

# 🔴 IMPORTANT: change this to your actual HF Space URL
HF_API_BASE = "https://Aftaab9-loan-default-backend.hf.space"

st.set_page_config(page_title="Loan Default Risk Predictor", page_icon="💰")

st.title("💰 Loan Default Risk Prediction App")

st.write(
    """
    This app sends the customer details to a **Hugging Face backend API**
    and predicts the **loan default risk**.
    """
)

GENDER_OPTIONS = ["Male", "Female"]
MARRIED_OPTIONS = ["Yes", "No"]
DEPENDENTS_OPTIONS = ["0", "1", "2", "3+"]
EDUCATION_OPTIONS = ["Graduate", "Not Graduate"]
SELF_EMPLOYED_OPTIONS = ["Yes", "No"]
PROPERTY_AREA_OPTIONS = ["Urban", "Semiurban", "Rural"]


def call_backend_one(payload: dict):
    url = HF_API_BASE + "/predict_one"
    try:
        resp = requests.post(url, json=payload, timeout=10)
        resp.raise_for_status()
        return resp.json(), None
    except Exception as e:
        return None, str(e)


with st.form("loan_form"):
    st.subheader("Applicant Details")

    col1, col2 = st.columns(2)

    with col1:
        gender = st.selectbox("Gender", GENDER_OPTIONS)
        married = st.selectbox("Marital Status", MARRIED_OPTIONS)
        dependents = st.selectbox("Number of Dependents", DEPENDENTS_OPTIONS)
        education = st.selectbox("Education", EDUCATION_OPTIONS)
        self_employed = st.selectbox("Self Employed", SELF_EMPLOYED_OPTIONS)
        property_area = st.selectbox("Property Area", PROPERTY_AREA_OPTIONS)

    with col2:
        applicant_income = st.number_input(
            "Applicant Income (monthly)",
            min_value=0.0,
            step=500.0,
            value=5000.0,
        )
        coapplicant_income = st.number_input(
            "Co-applicant Income (monthly)",
            min_value=0.0,
            step=500.0,
            value=0.0,
        )
        loan_amount = st.number_input(
            "Loan Amount (in thousands)",
            min_value=0.0,
            step=10.0,
            value=100.0,
            help="Example: 100 = 100,000 if your data is in thousands",
        )
        loan_amount_term = st.number_input(
            "Loan Term (in days)",
            min_value=30.0,
            step=30.0,
            value=360.0,
        )
        credit_history = st.select_slider(
            "Credit History (1 = good, 0 = poor)",
            options=[0.0, 1.0],
            value=1.0,
        )

    submitted = st.form_submit_button("Predict Risk")

if submitted:
    payload = {
        "gender": gender,
        "married": married,
        "dependents": dependents,
        "education": education,
        "self_employed": self_employed,
        "applicant_income": applicant_income,
        "coapplicant_income": coapplicant_income,
        "loan_amount": loan_amount,
        "loan_amount_term": loan_amount_term,
        "credit_history": credit_history,
        "property_area": property_area,
    }

    st.write("Sending data to backend API...")
    response, error = call_backend_one(payload)

    if error:
        st.error(f"Error while calling backend: {error}")
    else:
        label = int(response["label"])
        proba = float(response["probability"])
        proba_percent = round(proba * 100, 2)

        st.subheader("Prediction Result")

        if label == 1:
            st.error(f"⚠️ High Risk of Default ({proba_percent} %)")
            st.write(
                "The model indicates a **high probability of default**. "
                "The lender should consider stricter conditions or smaller loan amount."
            )
        else:
            st.success(f"✅ Low Risk of Default ({proba_percent} %)")
            st.write(
                "The model indicates a **low probability of default**. "
                "Still, final approval should follow internal credit policies."
            )

        st.metric("Probability of Default", f"{proba_percent} %")
