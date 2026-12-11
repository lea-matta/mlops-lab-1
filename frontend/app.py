import os

import requests
import streamlit as st

url = os.getenv("INFERENCE_URL", "http://127.0.0.1:8000")
st.title("Food-11 classifier")
uploaded = st.file_uploader("Upload a food image", type=["jpg", "jpeg", "png"])
if uploaded is not None:
    st.image(uploaded, width=300)
    try:
        response = requests.post(f"{url}/predict", timeout=30,
                                 files={"file": (uploaded.name, uploaded.getvalue(), uploaded.type)})
        if response.ok:
            result = response.json()
            st.write(f"**Prediction:** {result['category']} ({result['confidence']:.1%})")
        else:
            st.error(f"Inference returned {response.status_code}: {response.text}")
    except requests.RequestException as exc:
        st.error(f"Inference unavailable: {exc}")
