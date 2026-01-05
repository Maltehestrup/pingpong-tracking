import streamlit as st

st.set_page_config(
    page_title="Ping Pong Dashboard",
    page_icon="🏓",
    layout="centered"
)

st.title("🏓 Ping Pong Match Dashboard")
st.sidebar.success("Select a page above.")

st.header("Welcome!")

st.write("This app keeps track of ping pong matches played in Aller Media in order to find the best players in the organization!")
st.write("Please use the sidebar to navigate between pages.")
st.write("You can view past matches, input new ones, and see player statistics.")
st.info("Please reach out to Malte Hæstrup for any questions or issues regarding this app.")
