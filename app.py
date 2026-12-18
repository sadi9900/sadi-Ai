import os
import ast
import operator
import streamlit as st

st.set_page_config(page_title="SADI AI", page_icon="✦", layout="centered")

# Keep the API key in Streamlit Secrets or an environment variable.
API_KEY = st.secrets.get("OPENAI_API_KEY", os.getenv("OPENAI_API_KEY", "")) if hasattr(st, "secrets") else os.getenv("OPENAI_API_KEY", "")

st.markdown("""
<style>
.stApp { background: #090d16; color: #edf2ff; }
[data-testid="stHeader"] { background: rgba(0,0,0,0); }
.block-container { max-width: 850px; padding-top: 2.2rem; }
.hero { padding: 24px; border: 1px solid #26344f; border-radius: 20px;
        background: linear-gradient(135deg,#111a2b,#0b1020); margin-bottom: 20px; }
.hero h1 { margin: 0; color: #f4f7ff; letter-spacing: 1px; }
.hero p { color: #9eb2d7; margin-bottom: 0; }
.small { color: #8ea2c8; font-size: 13px; }
.stChatMessage { border: 1px solid #1d2a42; border-radius: 14px; }
.stButton button { border-radius: 12px; }
</style>
<div class="hero">
  <h1>✦ SADI AI</h1>
  <p>Your personal AI assistant · Version 1.0</p>
</div>
""", unsafe_allow_html=True)

st.caption("Ask questions, get help, and use the built-in calculator.")
if not API_KEY:
    st.info("Demo mode is active. Add an OpenAI API key in Streamlit Secrets to enable AI-powered replies. The calculator works without a key.")

def safe_calculate(expression: str):
    """Evaluate basic arithmetic only; never execute arbitrary Python."""
    allowed = {
        ast.Add: operator.add, ast.Sub: operator.sub,
        ast.Mult: operator.mul, ast.Div: operator.truediv,
        ast.Pow: operator.pow, ast.Mod: operator.mod,
        ast.USub: operator.neg, ast.UAdd: operator.pos,
    }
    def walk(node):
        if isinstance(node, ast.Expression):
            return walk(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in allowed:
            left, right = walk(node.left), walk(node.right)
            if isinstance(node.op, ast.Pow) and abs(right) > 8:
                raise ValueError("Exponent is too large.")
            return allowed[type(node.op)](left, right)
        if isinstance(node, ast.UnaryOp) and type(node.op) in allowed:
            return allowed[type(node.op)](walk(node.operand))
        raise ValueError("Only basic arithmetic is supported.")
    if len(expression) > 100:
        raise ValueError("Expression is too long.")
    return walk(ast.parse(expression, mode="eval"))

def ask_ai(messages):
    try:
        from openai import OpenAI
        client = OpenAI(api_key=API_KEY)
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": (
                    "You are SADI AI, a helpful, honest personal assistant. "
                    "Answer clearly and simply. If unsure, say so. "
                    "Do not claim to perform actions you cannot perform."
                )},
                *messages
            ],
            temperature=0.5,
        )
        return response.choices[0].message.content
    except Exception as exc:
        return ("AI service could not respond. Check that the API key and billing/API access "
                "are configured correctly. Technical detail: " + str(exc))

if "history" not in st.session_state:
    st.session_state.history = []

for item in st.session_state.history:
    with st.chat_message(item["role"]):
        st.markdown(item["content"])

prompt = st.chat_input("Message SADI AI...")
if prompt:
    st.session_state.history.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        if prompt.lower().startswith(("/calc ", "calc ")):
            expr = prompt.split(" ", 1)[1]
            try:
                answer = f"**Result:** `{safe_calculate(expr)}`"
            except Exception as exc:
                answer = f"Calculator error: {exc}"
        elif API_KEY:
            with st.spinner("SADI AI is thinking..."):
                answer = ask_ai(st.session_state.history)
        else:
            answer = ("I’m currently in demo mode, so I can use the calculator but "
                      "AI chat is not connected yet. To calculate, type for example: "
                      "`/calc (25*4)+10`. To enable AI chat, the site owner must add "
                      "an API key in the hosting settings.")
        st.markdown(answer)
    st.session_state.history.append({"role": "assistant", "content": answer})

with st.sidebar:
    st.title("About SADI AI")
    st.write("A beginner-friendly personal AI assistant.")
    st.write("**Tools available**")
    st.write("- Basic arithmetic calculator")
    st.write("- AI chat when an API key is configured")
    if st.button("Clear conversation"):
        st.session_state.history = []
        st.rerun()
    st.caption("Version 1.0 · Built with Python and Streamlit")
