import streamlit as st
import json
import time
from faker import Faker
import tiktoken

# --- CONFIGURATION & PRICING (Gemini Flash Pricing) ---
# Pricing per 1M tokens (Approximate for demo purposes)
PRICE_PER_1M_INPUT_TOKENS = 0.075  
PRICE_PER_1M_OUTPUT_TOKENS = 0.30

# Initialize Faker
fake = Faker()

# --- HELPER FUNCTIONS ---

def generate_customer_data(num_records):
    """Generates a list of nested JSON objects to simulate real customer data."""
    data = []
    for _ in range(num_records):
        data.append({
            "id": fake.uuid4(),
            "profile": {
                "first_name": fake.first_name(),
                "last_name": fake.last_name(),
                "email": fake.email(),
                "phone": fake.phone_number()
            },
            "location": {
                "address": fake.street_address(),
                "city": fake.city(),
                "state": fake.state(),
                "zip": fake.zipcode(),
                "country": "USA"
            },
            "metadata": {
                "signup_date": str(fake.date_this_decade()),
                "status": fake.random_element(elements=("Active", "Inactive", "Premium"))
            }
        })
    return data

def convert_to_toon_format(json_data):
    """
    Simulates a TOON (Token-Oriented Object Notation) conversion.
    Strategy: Header row followed by pipe-delimited values.
    Flattens nested objects to maximize efficiency.
    """
    if not json_data:
        return ""
    
    # 1. Define Headers (Flattened)
    headers = [
        "id", "first", "last", "email", "phone", 
        "addr", "city", "st", "zip", "cntry", 
        "date", "status"
    ]
    
    lines = []
    # Add Header Line
    lines.append("|".join(headers))
    
    # 2. Add Data Rows
    for entry in json_data:
        row = [
            entry["id"],
            entry["profile"]["first_name"],
            entry["profile"]["last_name"],
            entry["profile"]["email"],
            entry["profile"]["phone"],
            entry["location"]["address"],
            entry["location"]["city"],
            entry["location"]["state"],
            entry["location"]["zip"],
            "USA", # optimized constant
            entry["metadata"]["signup_date"],
            entry["metadata"]["status"]
        ]
        # Clean data to remove accidental separators
        clean_row = [str(item).replace("|", "") for item in row]
        lines.append("|".join(clean_row))
        
    return "\n".join(lines)

def count_tokens(text):
    """Accurate token counting using OpenAI's encoding (standard proxy)."""
    encoding = tiktoken.get_encoding("cl100k_base")
    return len(encoding.encode(text))

def calculate_cost(tokens):
    return (tokens / 1_000_000) * PRICE_PER_1M_INPUT_TOKENS

# --- MAIN APP UI ---

st.set_page_config(page_title="AI Efficiency Demo", layout="wide")

st.title("⚡ AI Payload Optimizer: JSON vs. TOON")
st.markdown("""
This demo simulates sending customer data to an LLM for analysis.
It compares the **standard JSON format** against **TOON (Token-Oriented Object Notation)** to demonstrate cost and latency savings.
""")

st.divider()

# --- SIDEBAR ---
with st.sidebar:
    st.header("⚙️ Simulation Settings")
    num_users = st.slider("Number of Customer Records", min_value=10, max_value=500, value=50, step=10)
    st.info("Increase records to see the 'Scale Up' savings grow.")
    
    run_btn = st.button("🚀 Run Analysis Simulation", type="primary")

# --- APP LOGIC ---

if run_btn:
    # 1. Generate Data
    with st.spinner("Generating mock enterprise data..."):
        raw_data = generate_customer_data(num_users)
        
        # Prepare Payloads
        json_payload = json.dumps(raw_data, indent=2)
        toon_payload = convert_to_toon_format(raw_data)
        
        # Calculate Metrics
        json_tokens = count_tokens(json_payload)
        toon_tokens = count_tokens(toon_payload)
        
        json_cost = calculate_cost(json_tokens)
        toon_cost = calculate_cost(toon_tokens)
        
        savings_pct = ((json_tokens - toon_tokens) / json_tokens) * 100
        
        # Simulating LLM Processing Time (TOON is slightly faster due to size)
        time.sleep(1) 

    # 2. Display Results
    col1, col2 = st.columns(2)

    # --- COLUMN 1: STANDARD JSON ---
    with col1:
        st.subheader("🔴 Approach A: Standard JSON")
        st.metric(label="Token Usage", value=f"{json_tokens:,} tokens")
        st.metric(label="Cost (Single Call)", value=f"${json_cost:.5f}")
        
        with st.expander("📦 View JSON Payload (Heavy)", expanded=False):
            st.code(json_payload, language="json")
        
        st.success("LLM Response: Analysis complete. Found 3 premium users in NY.")

    # --- COLUMN 2: TOON OPTIMIZED ---
    with col2:
        st.subheader("🟢 Approach B: TOON Optimized")
        st.metric(label="Token Usage", value=f"{toon_tokens:,} tokens", delta=f"-{savings_pct:.1f}% Savings")
        st.metric(label="Cost (Single Call)", value=f"${toon_cost:.5f}", delta=f"- ${(json_cost - toon_cost):.5f}")
        
        with st.expander("📦 View TOON Payload (Compact)", expanded=True):
            st.code(toon_payload, language="text")
            st.caption("Note: Headers defined once. Syntax removed. Structure maintained.")

        st.success("LLM Response: Analysis complete. Found 3 premium users in NY.")

    st.divider()

    # --- ROI CALCULATOR ---
    st.header("💰 Business Impact Projection")
    
    roi_col1, roi_col2, roi_col3 = st.columns(3)
    
    calls_per_month = roi_col1.number_input("API Calls per Month", value=100_000, step=10_000)
    
    monthly_json = calls_per_month * json_cost
    monthly_toon = calls_per_month * toon_cost
    monthly_save = monthly_json - monthly_toon
    yearly_save = monthly_save * 12
    
    roi_col2.metric("Monthly Cost (JSON)", f"${monthly_json:,.2f}")
    roi_col2.metric("Monthly Cost (TOON)", f"${monthly_toon:,.2f}", delta="-High Efficiency")
    
    roi_col3.metric("🔥 Projected Annual Savings", f"${yearly_save:,.2f}")

else:
    st.info("👈 Adjust the number of records in the sidebar and click 'Run Analysis' to start.")
