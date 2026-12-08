import streamlit as st
import pandas as pd

st.set_page_config(page_title="Lab Gas Expense Monitor", layout="wide")

if "records" not in st.session_state:
    st.session_state.records = []

GAS_TYPES = ["LPG", "Oxygen", "Acetylene", "Nitrogen", "CO2", "Argon"]

def compute_cost(qty, price):
    return qty * price

def is_abnormal(cost, df):
    if len(df) < 3:
        return False
    return cost > df["Cost"].mean() * 1.5

tab1, tab2, tab3, tab4 = st.tabs(["Dashboard", "Data Entry", "Records", "About Team"])

with tab2:
    st.subheader("Add Gas Usage")
    lab = st.text_input("Lab / Department")
    gas = st.selectbox("Gas Type", GAS_TYPES)
    qty = st.number_input("Quantity (kg or cylinders)", value=0.0)
    price = st.number_input("Unit Price (PHP)", value=0.0)
    date = st.date_input("Date")

    if st.button("Add Record"):
        if lab.strip() == "":
            st.warning("Lab name cannot be blank.")
        elif qty <= 0:
            st.error("Quantity must be greater than zero.")
        elif price <= 0:
            st.error("Price must be greater than zero.")
        else:
            cost = compute_cost(qty, price)
            df_now = pd.DataFrame(st.session_state.records)
            flag = df_now.empty is False and is_abnormal(cost, df_now)
            st.session_state.records.append({
                "Date": str(date), "Lab": lab.strip(), "Gas": gas,
                "Quantity": qty, "Unit Price": price, "Cost": cost,
                "Abnormal": "Yes" if flag else "No",
            })
            st.success("Record added.")
            if flag:
                st.warning("Abnormal usage detected for this entry.")

df = pd.DataFrame(st.session_state.records)

with tab1:
    st.subheader("Dashboard")
    if df.empty:
        st.info("No records yet. Add data in the Data Entry tab.")
    else:
        c1, c2, c3 = st.columns(3)
        c1.metric("Total Expense (PHP)", f"{df['Cost'].sum():,.2f}")
        c2.metric("Average Cost per Entry", f"{df['Cost'].mean():,.2f}")
        c3.metric("Abnormal Entries", int((df["Abnormal"] == "Yes").sum()))
        st.bar_chart(df.groupby("Gas")["Cost"].sum())
        st.line_chart(df.set_index("Date")["Cost"])

with tab3:
    st.subheader("Records")
    if df.empty:
        st.info("Nothing to show yet.")
    else:
        st.dataframe(df, use_container_width=True)
        st.download_button("Download CSV", df.to_csv(index=False), "gas_records.csv", "text/csv")
    up = st.file_uploader("Reload saved CSV", type="csv")
    if up is not None:
        st.session_state.records = pd.read_csv(up).to_dict("records")
        st.success("Records loaded. Refresh the tab to view.")

with tab4:
    st.subheader("About Team")
    st.write("BES 212 Final Project")
    st.write("Members: Member 1 (UI/UX), Member 2 (Logic), Member 3 (Data/Deployment)")
