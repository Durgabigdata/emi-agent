import os
import json
import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI
from tools import calculate_emi

# ---------------- CONFIG ----------------
load_dotenv()

api_key = st.secrets.get("OPENROUTER_API_KEY", os.getenv("OPENROUTER_API_KEY"))

client = OpenAI(
    api_key=api_key,
    base_url="https://openrouter.ai/api/v1"
)

# ---------------- TOOL SCHEMA ----------------
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "calculate_emi",
            "description": "Calculate loan EMI using principal amount, annual interest rate and loan duration in years",
            "parameters": {
                "type": "object",
                "properties": {
                    "principal": {"type": "number"},
                    "annual_interest_rate": {"type": "number"},
                    "years": {"type": "integer"}
                },
                "required": ["principal", "annual_interest_rate", "years"]
            }
        }
    }
]

# ---------------- LLM ----------------
def ask_llm(messages):
    return client.chat.completions.create(
        model="openai/gpt-4o-mini",
        messages=messages,
        tools=TOOLS,
        tool_choice="auto"
    )

# ---------------- AGENT ----------------
def run_agent(user_input):

    messages = [
        {"role": "system", "content": "You are a friendly Indian finance assistant. Respond clearly with rupee formatting."},
        {"role": "user", "content": user_input}
    ]

    response = ask_llm(messages)
    msg = response.choices[0].message

    if msg.tool_calls:
        tool_call = msg.tool_calls[0]
        args = json.loads(tool_call.function.arguments)

        result = calculate_emi(
            principal=args["principal"],
            annual_interest_rate=args["annual_interest_rate"],
            years=args["years"]
        )

        messages.append(msg)
        messages.append({
            "role": "tool",
            "tool_call_id": tool_call.id,
            "content": json.dumps(result)
        })

        final = ask_llm(messages)
        return final.choices[0].message.content

    return msg.content


# ---------------- PAGE STYLE ----------------
st.set_page_config(page_title="EMI AI Assistant", page_icon="💰", layout="wide")

st.markdown("""
<style>
.big-title {
    font-size:38px;
    font-weight:700;
    margin-bottom:10px;
}

/* USER MESSAGE */
.user-card {
    background: #E3F2FD;
    color: #000000;
    padding:14px;
    border-radius:12px;
    margin:8px 0;
    border-left:6px solid #2196F3;
    font-size:16px;
}

/* BOT MESSAGE */
.bot-card {
    background: #E8F5E9;
    color: #000000;
    padding:14px;
    border-radius:12px;
    margin:8px 0;
    border-left:6px solid #4CAF50;
    font-size:16px;
}
</style>
""", unsafe_allow_html=True)

# ---------------- SIDEBAR ----------------
with st.sidebar:
    st.title("💰 EMI Assistant")
    st.write("This AI calculates loan EMI instantly.")

    st.divider()
    st.subheader("Try examples:")
    examples = [
        "5 lakh loan at 9% for 5 years",
        "Home loan 40 lakh 8.5% 20 years",
        "Car loan 8 lakh 11% 7 years",
        "What is EMI?"
    ]

    for ex in examples:
        if st.button(ex):
            st.session_state.example = ex

# ---------------- MAIN ----------------
st.markdown('<div class="big-title">🏦 Smart EMI Calculator Agent</div>', unsafe_allow_html=True)
st.write("Ask naturally — no fixed format required.")

if "chat" not in st.session_state:
    st.session_state.chat = []

# Use example if clicked
user_input = st.chat_input("Type your question here...")
if "example" in st.session_state:
    user_input = st.session_state.example
    del st.session_state.example

# Run agent
if user_input:
    st.session_state.chat.append(("user", user_input))

    with st.spinner("🤖 Calculating EMI..."):
        reply = run_agent(user_input)

    st.session_state.chat.append(("assistant", reply))

# ---------------- CHAT DISPLAY ----------------
for role, message in st.session_state.chat:
    if role == "user":
        st.markdown(f'<div class="user-card">👤 <b>You:</b><br>{message}</div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="bot-card">🤖 <b>Assistant:</b><br>{message}</div>', unsafe_allow_html=True)
