"""Load each ML model once per server process (Streamlit cache)."""
import streamlit as st

from ai import phishing, predictor


@st.cache_resource(show_spinner="Loading password model...")
def password_model():
    return predictor.load_model()


@st.cache_resource(show_spinner="Loading phishing model...")
def phishing_model():
    return phishing.load_or_train()
