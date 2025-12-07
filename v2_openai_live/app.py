import streamlit as st
import json
import time
from faker import Faker
import tiktoken
from openai import OpenAI

# --- CONFIGURATION & PRICING (GPT-4o-mini) ---
# Pricing per 1M tokens (Official OpenAI Pricing)
PRICE_PER_1M_INPUT_TOKENS = 0.15  
PRICE_PER_1M_OUTPUT_TOKENS = 0.60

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
                "state": fake.state_abbr(),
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
            "USA", 
            entry["metadata"]["signup_date"],
            entry["metadata"]["status"]
        ]
        # Simple sanitation to prevent pipe conflicts
        clean_row = [str(item).replace("|", "") for item in row]
        lines.append("|".join(clean_row))
        
    return "\n".join(lines)

def count_tokens(text):
    """Accurate token counting using OpenAI's encoding."""
    try:
        encoding = tiktoken.get_encoding("cl100k_base")
        return len(encoding.encode(text))
    except Exception:
        return len(text) // 4  # Fallback approximation

def calculate_input_cost(tokens):
    return (tokens / 1_000_000) * PRICE_PER_1M_INPUT_TOKENS

def call_llm(api_key, payload, is_toon=False):
    """Calls GPT-4o-mini with the provided payload."""
    client = OpenAI(api_key=api_key)
    
    system_prompt = "You are a data analyst. Summarize the user demographics (Location, Status distribution) from the provided data concisely."
    
    if is_toon:
        # We give the model a hint on how to read TOON
        user_prompt = f"Data is in TOON format (Header|Row pipe separated). Parse and summarize:\n\n{payload}"
    else:
        user_prompt = f"Data is in JSON format. Parse and summarize:\n\n{payload}"

    try:
        start_time = time.time()
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            max_tokens=150
        )
        latency = time.time() - start_time
        
        content = response.choices[0].message.content
        usage = response.usage
        
        return {
            "content": content,
            "input_tokens": usage.prompt_tokens,
            "output_tokens": usage.completion_tokens,
            "latency": latency,
            "success": True
        }
    except Exception as e:
        return {"success": False, "error": str(e)}

# --- MAIN APP UI ---

st.set_page_config(page_title="TOON vs JSON Demo", layout="wide")

st.title("⚡ AI Payload Optimizer: JSON vs. TOON")
st.markdown("Real-time comparison using **gpt-4o-mini**.")
st.divider()

# --- SIDEBAR ---
with st.sidebar:
    st.header("1. Credentials")
    api_key = st.text_input("OpenAI API Key", type="password", placeholder="sk-...")
    
    st.header("2. Simulation Settings")
    num_users = st.slider("Number of Customer Records", 10, 100, 20, step=10)
    
    run_btn = st.button("🚀 Run Live Analysis", type="primary", disabled=not api_key)

# --- APP LOGIC ---

if run_btn and api_key:
    
    # 1. Generate Data
    with st.spinner("Generating mock data and optimizing payloads..."):
        raw_data = generate_customer_data(num_users)
        
        # Prepare Payloads
        json_payload = json.dumps(raw_data, indent=2)
        toon_payload = convert_to_toon_format(raw_data)
        
        # Pre-calc input tokens (for display consistency)
        json_input_tokens = count_tokens(json_payload)
        toon_input_tokens = count_tokens(toon_payload)
        
    # 2. Call LLM (Parallel-ish feel)
    col1, col2 = st.columns(2)
    
    # --- LEFT: JSON CALL ---
    with col1:
        st.subheader("🔴 Approach A: Standard JSON")
        with st.spinner("Sending JSON to GPT-4o-mini..."):
            json_res = call_llm(api_key, json_payload, is_toon=False)
        
        if json_res["success"]:
            # Display Metrics
            m1, m2, m3 = st.columns(3)
            m1.metric("Input Tokens", f"{json_res['input_tokens']:,}")
            m2.metric("Latency", f"{json_res['latency']:.2f}s")
            cost = calculate_input_cost(json_res['input_tokens'])
            m3.metric("Input Cost", f"${cost:.6f}")
            
            with st.expander("View Payload", expanded=False):
                st.code(json_payload, language="json")
            
            st.success(f"**AI Summary:**\n\n{json_res['content']}")
        else:
            st.error(f"Error: {json_res['error']}")

    # --- RIGHT: TOON CALL ---
    with col2:
        st.subheader("🟢 Approach B: TOON Optimized")
        with st.spinner("Sending TOON to GPT-4o-mini..."):
            toon_res = call_llm(api_key, toon_payload, is_toon=True)
            
        if toon_res["success"]:
            # Calculate Savings
            saved_tokens = json_res['input_tokens'] - toon_res['input_tokens']
            saved_pct = (saved_tokens / json_res['input_tokens']) * 100
            
            # Display Metrics
            m1, m2, m3 = st.columns(3)
            m1.metric("Input Tokens", f"{toon_res['input_tokens']:,}", delta=f"-{saved_pct:.1f}%")
            m2.metric("Latency", f"{toon_res['latency']:.2f}s", delta=f"{(json_res['latency'] - toon_res['latency']):.2f}s")
            
            cost = calculate_input_cost(toon_res['input_tokens'])
            json_cost = calculate_input_cost(json_res['input_tokens'])
            m3.metric("Input Cost", f"${cost:.6f}", delta=f"-${(json_cost - cost):.6f}")

            with st.expander("View Payload", expanded=True):
                st.code(toon_payload, language="text")
            
            st.success(f"**AI Summary:**\n\n{toon_res['content']}")
        else:
            st.error(f"Error: {toon_res['error']}")

elif not api_key:
    st.info("👈 Please enter your OpenAI API Key in the sidebar to start.")
