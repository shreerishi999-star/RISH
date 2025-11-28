import streamlit as st
import pandas as pd

# --- CONFIGURATION / LOAD DATA ---
# You need a CSV (or Excel) with columns: Symbol, Name, Sector, Weight_pct, Price
# For example: “nifty50_components.csv”
@st.cache_data
def load_data(file_path='nifty50_components.csv'):
    df = pd.read_csv(file_path)
    return df

df = load_data()

st.title("NIFTY Contribution & Impact Calculator")

st.write("### NIFTY-50 Constituents and their Sector-wise Distribution")
st.dataframe(df)

# --- Step 2: Sector-wise dataset
sector_df = df.groupby('Sector').agg(
    total_weight = ('Weight_pct', 'sum'),
    components = ('Symbol', lambda x: list(x))
).reset_index()

st.write("### Sector-wise weight distribution")
st.dataframe(sector_df)

# --- Step 3 & 4: Contribution and Impact Estimation
st.write("## Estimate index impact due to stock moves")

nifty_level = st.number_input("Enter current NIFTY level", value=20000.0, format="%.2f")

st.write("Stock move impact calculator for NIFTY:")

col1, col2 = st.columns(2)
with col1:
    selected_stock = st.selectbox("Select stock (symbol)", df['Symbol'].tolist())
with col2:
    price_change_pct = st.number_input("Enter hypothetical % change in stock price", value=1.0, format="%.2f")

# Find stock info
stock = df[df['Symbol'] == selected_stock].iloc[0]
weight = stock['Weight_pct']  # in %
# approximate NIFTY change in % due to this stock
nifty_pct_change = (weight * price_change_pct) / 100
# approximate NIFTY point change
nifty_point_change = nifty_level * (nifty_pct_change / 100)

st.write(f"**{selected_stock}** with weight **{weight:.2f}%**")
st.write(f"If **{selected_stock}** moves by **{price_change_pct:.2f}%**, estimated NIFTY change is about **{nifty_pct_change:.4f}%** → ~ **{nifty_point_change:.2f} points**")

# Bulk scenario: multiple stocks or entire index
st.write("### Scenario: Single-stock big move (±100, ±200, ±250, ±500 points of NIFTY)")

target_point_changes = [100, 200, 250, 500]
st.write("For each target NIFTY point move, what % should the selected stock move by (assuming only that stock moves):")

for tp in target_point_changes:
    needed_pct = (tp / nifty_level) * 100 / (weight)
    st.write(f"- To move NIFTY by **{tp} pts**, {selected_stock} needs to move **{needed_pct:.2f}%**")

