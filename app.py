import streamlit as st

st.title("Group 34 - Launching Mechanism")
st.header("Stopping Distance Calculator")

distance = st.number_input("Target distance (m)", 
                           min_value=1.0,
                           max_value=2.0,
                           step=0.01)

st.write("Your target distance is:", distance, "m")
