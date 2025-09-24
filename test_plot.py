import streamlit as st
import plotly.graph_objects as go

st.title("Simple Plot Test")
st.write("If you see the chart below, Plotly is working correctly.")

# Create a very simple figure
fig = go.Figure(data=go.Scatter(x=[1, 2, 3, 4], y=[10, 11, 12, 13]))

st.plotly_chart(fig)