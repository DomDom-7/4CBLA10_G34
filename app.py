# The app displayed to the user - Frontend

import streamlit as st
import calculations as calc
import experimental_data as exp
import parameters as par

st.set_page_config(page_title = '4CBL10 Group 34 Calculator', layout = 'wide', initial_sidebar_state = 'expanded')

st.title("Group 34 - Launching Mechanism Calculator")
st.header("Stopping Distance Calculator")

target_distance = st.sidebar.number_input("Target distance (m)", 
                           min_value = 1.0,
                           max_value = 2.0,
                           value = 1.5,
                           step = 0.01,
                           format = "%.2f")

st.write("Your target distance is:", distance, "m")
