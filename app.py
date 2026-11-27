import streamlit as st
import pandas as pd
import numpy as np
import auth

st.set_page_config(
    page_title="Electricity Prediction System",
    page_icon="⚡",
    layout="wide"
)

auth.create_database()

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "user_name" not in st.session_state:
    st.session_state.user_name = ""

st.title("⚡ Household Electricity Consumption Prediction System")

if not st.session_state.logged_in:

    st.write("Welcome! Please login or create your account.")

    choice = st.selectbox(
        "Choose an option",
        ["Login", "Sign Up"]
    )

    if choice == "Sign Up":

        st.subheader("Create Your Account")

        name = st.text_input("Full Name")
        email = st.text_input("Email Address")
        password = st.text_input("Password", type="password")
        confirm_password = st.text_input(
            "Confirm Password",
            type="password"
        )

        if st.button("Create Account"):

            if not name or not email or not password:
                st.error("Please fill in all fields.")

            elif "@" not in email:
                st.error("Please enter a valid email address.")

            elif len(password) < 8:
                st.error("Password must contain at least 8 characters.")

            elif password != confirm_password:
                st.error("Passwords do not match.")

            else:
                result = auth.signup(name, email, password)

                if result:
                    st.success("Account created successfully! Please login.")
                else:
                    st.error("This email is already registered.")

    else:

        st.subheader("User Login")

        email = st.text_input("Email Address")
        password = st.text_input("Password", type="password")

        if st.button("Login"):

            user = auth.login(email, password)

            if user:
                st.session_state.logged_in = True
                st.session_state.user_name = user[1]
                st.rerun()

            else:
                st.error("Incorrect email or password.")

else:

    st.sidebar.success(
        "Welcome, " + st.session_state.user_name
    )

    if st.sidebar.button("Logout"):
        st.session_state.logged_in = False
        st.session_state.user_name = ""
        st.rerun()

    st.subheader("Electricity Consumption Dashboard")

    try:
        try:
            data = pd.read_csv(
                "household_power_consumption.txt",
                sep=";",
                low_memory=False,
                nrows=10000
            )
        except FileNotFoundError:
            data = pd.read_csv(
                "household_power_consumption",
                sep=";",
                low_memory=False,
                nrows=10000
            )

        data.replace("?", np.nan, inplace=True)

        data["Global_active_power"] = pd.to_numeric(
            data["Global_active_power"],
            errors="coerce"
        )

        data.dropna(
            subset=["Global_active_power"],
            inplace=True
        )

        st.success("Electricity dataset loaded successfully!")

        st.subheader("Dataset Preview")
        st.dataframe(data.head(10))

        st.subheader("Dataset Information")

        col1, col2 = st.columns(2)

        col1.metric("Total Rows", len(data))
        col2.metric("Total Columns", len(data.columns))

        st.subheader("Electricity Consumption Graph")

        st.line_chart(
            data["Global_active_power"].head(100)
        )

        st.subheader("Sample Electricity Prediction")

        average_power = data["Global_active_power"].mean()

        st.metric(
            "Estimated Average Consumption",
            str(round(average_power, 3)) + " kW"
        )

        st.info(
            "This is an average-based sample estimate, "
            "not a trained machine learning prediction."
        )

    except Exception as e:
        st.error("Dataset Error: " + str(e))