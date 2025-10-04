# ---------- Import Libraries ----------
import matplotlib
matplotlib.use("Agg")  # Fix for Streamlit headless
import matplotlib.pyplot as plt
import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime
import os

# ---------- Page Config ----------
st.set_page_config(page_title="💰 Expense Tracker", layout="wide")
st.title("💰 Personal & Gaming Expense Tracker")

# ---------- Session State ----------
csv_file = "expenses.csv"

if 'df' not in st.session_state:
    if os.path.exists(csv_file):
        st.session_state.df = pd.read_csv(csv_file, parse_dates=['DateTime'])
    else:
        st.session_state.df = pd.DataFrame(
            columns=['DateTime', 'Category', 'Product', 'Game_Item', 'Payment_Mode', 'Amount', 'Description']
        )

# ---------- Predefined Products by Category ----------
products_by_category = {
    'Food': ['Subway Lunch', 'Pizza', 'Burger', 'Coffee', 'Snacks', 'Grocery Meal'],
    'Groceries': ['Rice', 'Vegetables', 'Fruits', 'Milk', 'Eggs', 'Toiletries'],
    'Transport': ['Petrol', 'Diesel', 'Bus Ticket', 'Train Ticket', 'Taxi Ride', 'Bike Service'],
    'Shopping': ['Clothes', 'Shoes', 'Watch', 'Bag', 'Perfume'],
    'Clothes & Accessories': ['T-Shirt', 'Jeans', 'Shoes', 'Cap', 'Belt', 'Wallet'],
    'Electronics & Gadgets': ['Mobile', 'Laptop', 'Headphones', 'Charger', 'Power Bank'],
    'Utilities': ['Electricity Bill', 'Water Bill', 'Gas Bill', 'Internet Recharge', 'DTH'],
    'Health & Fitness': ['Gym Membership', 'Doctor Visit', 'Medicine', 'Protein Supplement'],
    'Gaming': ['Game Top-Up', 'Battle Pass', 'Skin Purchase'],
    'Entertainment': ['Movie Ticket', 'OTT Subscription', 'Concert Ticket'],
    'Education': ['Books', 'Course', 'Exam Fees', 'Stationery'],
    'Gifts & Donations': ['Birthday Gift', 'Wedding Gift', 'Donation'],
    'Travel & Trips': ['Flight Ticket', 'Hotel Stay', 'Food on Trip', 'Cab on Trip'],
    'Housing & Rent': ['Rent', 'Maintenance', 'Furniture', 'Cleaning Service'],
    'Savings & Investments': ['FD', 'Mutual Fund', 'Stocks', 'Gold Purchase'],
    'Insurance': ['Health Insurance', 'Car Insurance', 'Life Insurance'],
    'EMI / Loans': ['Car EMI', 'Home EMI', 'Personal Loan EMI'],
    'Pets': ['Pet Food', 'Vet Visit', 'Toys', 'Accessories'],
    'Other': ['Miscellaneous']
}

# ---------- Add Expense Section ----------
st.header("➕ Add New Expense")
with st.form("expense_form"):
    col1, col2 = st.columns(2)

    with col1:
        date = st.date_input("Date", datetime.today())
        expense_time = st.time_input("Time", datetime.now().time())
        category = st.selectbox("Category", list(products_by_category.keys()))

        predefined_products = products_by_category.get(category, [])
        product = st.selectbox("Product / Item Name", predefined_products + ["Other"])
        if product == "Other":
            product = st.text_input("Enter Product Name", placeholder="e.g., iPhone, Petrol, Lunch")

    with col2:
        amount = st.number_input("Amount (₹)", min_value=0.0, step=0.5)
        payment_mode = st.selectbox(
            "Payment Mode",
            ['UPI', 'Credit Card', 'Debit Card', 'Cash', 'Wallet (Paytm/PhonePe)', 'Other']
        )

        if category == "Gaming":
            game_item_selected = st.selectbox(
                "🎮 Game Currency",
                [
                    'UC (BGMI)', 'Diamonds (Free Fire)', 'CP (COD Mobile)',
                    'Gems (Clash of Clans)', 'V-Bucks (Fortnite)', 'Valorant Points',
                    'Robux (Roblox)', 'Other Game Currency'
                ]
            )
            if game_item_selected == "Other Game Currency":
                game_item_selected = st.text_input("Enter Game Currency Name", placeholder="e.g., Silver, Gems")
        else:
            game_item_selected = ""

    submitted = st.form_submit_button("💾 Add Expense")
    if submitted:
        if amount > 0:
            datetime_expense = datetime.combine(date, expense_time)
            description_parts = [category]
            if product:
                description_parts.append(product)
            if game_item_selected:
                description_parts.append(game_item_selected)
            description_parts.append(payment_mode)
            description = " | ".join(description_parts)

            new_row = pd.DataFrame(
                [[datetime_expense, category, product, game_item_selected, payment_mode, amount, description]],
                columns=st.session_state.df.columns
            )
            st.session_state.df = pd.concat([st.session_state.df, new_row], ignore_index=True)
            st.session_state.df.to_csv(csv_file, index=False)
            st.success(f"🎉 Added ₹{amount:,.2f} to {category} ({product}) successfully!")
        else:
            st.warning("⚠️ Please enter an amount greater than 0.")

# ---------- Expense History & Analytics ----------
if not st.session_state.df.empty:
    df = st.session_state.df.copy()
    df['DateTime'] = pd.to_datetime(df['DateTime'])
    df['Date'] = df['DateTime'].dt.date
    df['Month'] = df['DateTime'].dt.to_period('M').astype(str)

    st.header("📋 Expense History")

    colf1, colf2 = st.columns([2,1])
    with colf1:
        product_filter = st.text_input("🔍 Search by Product Name").strip().lower()
    with colf2:
        category_filter = st.selectbox("📂 Filter by Category", ["All"] + list(products_by_category.keys()))

    filtered_df = df.copy()
    if product_filter:
        filtered_df = filtered_df[filtered_df['Product'].fillna("").str.contains(product_filter, case=False, na=False)]
    if category_filter != "All":
        filtered_df = filtered_df[filtered_df['Category'] == category_filter]

    st.dataframe(filtered_df, use_container_width=True)

    csv = filtered_df.to_csv(index=False).encode('utf-8')
    st.download_button("⬇️ Download CSV", data=csv, file_name='expense_data.csv', mime='text/csv')

    st.header("📊 Analytics Dashboard")
    total_spent = df['Amount'].sum()
    avg_per_month = df.groupby('Month')['Amount'].sum().mean() if not df.empty else 0
    today_spent = df[df['Date'] == datetime.today().date()]['Amount'].sum()
    gaming_spent = df[df['Category'] == 'Gaming']['Amount'].sum()

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("💸 Total Spent", f"₹{total_spent:,.2f}")
    col2.metric("🎮 Gaming Spent", f"₹{gaming_spent:,.2f}")
    col3.metric("📆 Avg per Month", f"₹{avg_per_month:,.2f}")
    col4.metric("📍 Today’s Spending", f"₹{today_spent:,.2f}")

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("📅 Monthly Spending")
        monthly = df.groupby('Month')['Amount'].sum()
        st.bar_chart(monthly)

    with col2:
        st.subheader("📂 Spending by Category")
        category_data = df.groupby('Category')['Amount'].sum()
        fig, ax = plt.subplots()
        category_data.plot.pie(
            autopct='%1.1f%%', 
            ax=ax, 
            startangle=90, 
            shadow=True, 
            colors=plt.cm.Paired.colors
        )
        ax.set_ylabel("")
        st.pyplot(fig)

    st.subheader("📈 Daily Spending Trend")
    daily = df.groupby('Date')['Amount'].sum()
    st.line_chart(daily)

    gaming_data = df[df['Category'] == 'Gaming']
    if not gaming_data.empty:
        st.subheader("🎮 Gaming Expenses Breakdown")
        game_summary = gaming_data.groupby('Game_Item')['Amount'].sum()
        st.bar_chart(game_summary)

    st.subheader("💳 Payment Mode Breakdown")
    pay_mode_data = df.groupby('Payment_Mode')['Amount'].sum()
    st.bar_chart(pay_mode_data)

else:
    st.info("📌 No expenses yet. Start adding and track your spending! 💡")
