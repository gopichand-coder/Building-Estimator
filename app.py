import streamlit as st

st.title("Plan & C/S Building Estimator")
st.write("My tech fest app is live!")

plan = st.file_uploader("Upload Floor Plan", type=["png", "jpg", "jpeg"])
cs = st.file_uploader("Upload Cross-Section (C/S)", type=["png", "jpg", "jpeg"])
