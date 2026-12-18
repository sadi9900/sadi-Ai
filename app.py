
import ast
import operator
import streamlit as st
from openai import OpenAI

st.set_page_config(
    page_title="SADI AI",
    page_icon="✦",
    layout="centered"
)

# AI Provider settings
API_KEY = st.secrets.get("AI_API_KEY", "")
BASE_URL = st.secrets.get("AI_BASE_URL", "")
MODEL = st.secrets.get("AI_MODEL", "")

# Dark UI
st.markdown("""
<style>
.stApp {
    background: #090d16;
    color: #edf2ff;
}
.block-container {
    max-width: 850px;
    padding-top: 2rem;
}
.hero {
    padding: 25px;
    border: 1px solid #26344f;
    border-radius: 20px;
    background: linear-gradient(135deg,#111a2b,#0b1020);
    margin-bottom: 20px;
}
.hero h1 {
    color: #f4f7ff;
}
.hero p {
    color: #9eb2d7;
}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
<h1>✦ SADI AI</h1>
<p>Your Personal AI Assistant · Version 2.0</p>
</div>
""", unsafe_allow_html=True)

# Calculator
def calculate(expression):
    allowed = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.Pow: operator.pow,
        ast.Mod: operator.mod,
        ast.USub: operator.neg,
        ast.UAdd: operator.pos
    }

    def solve(node):
        if isinstance(node, ast.Expression):
            return solve(node.body)

        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return node.value

        if isinstance(node, ast.BinOp) and type(node.op) in allowed:
            a = solve(node.left)
            b = solve(node.right)

            if isinstance(node.op, ast.Pow) and abs(b) > 8:
                raise ValueError("Exponent too large")

            return allowed[type(node.op)](a, b)

        if isinstance(node, ast.UnaryOp) and type(node.op) in allowed:
            return allowed[type(node.op)](solve(node.operand))

        raise ValueError("Invalid mathematical expression")

    if len(expression) > 150:
        raise ValueError("Expression too long")

    result = solve(ast.parse(expression, mode="eval"))

    if abs(result) > 10**100:
        raise ValueError("Result too large")

    return result


# AI Brain
def ask_ai(messages):
    client = OpenAI(
        api_key=API_KEY,
        base_url=BASE_URL
    )

    system_prompt = """
    You are SADI AI, a helpful personal AI assistant.

    Rules:
    - Understand Bengali and English.
    - Reply in the user's language.
    - Explain mathematics step by step.
    - Give clear and useful answers.
    - Remember the conversation context provided.
    - Never invent facts.
    - Admit when you do not know something.
    """

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            *messages[-16:]
        ],
        temperature=0.6,
        max_tokens=1000
    )

    return response.choices[0].message.content


# Provider status
if API_KEY and BASE_URL and MODEL:
    st.success("AI Brain configuration detected.")
else:
    st.warning("AI Brain is not connected yet.")
    st.caption("Add your AI provider settings in Streamlit Secrets.")

# Calculator section
with st.expander("🧮 Smart Calculator"):
    expression = st.text_input(
        "Enter calculation",
        placeholder="(25 + 5) * 3"
    )

    if st.button("Calculate"):
        try:
            st.write("Result:", calculate(expression))
        except Exception as error:
            st.error(str(error))


# Conversation memory
if "history" not in st.session_state:
    st.session_state.history = []

for message in st.session_state.history:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# Chat interface
prompt = st.chat_input("Ask SADI AI anything...")

if prompt:
    st.session_state.history.append({
        "role": "user",
        "content": prompt
    })

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):

        if prompt.lower().startswith("/calc "):
            try:
                answer = str(calculate(prompt[6:]))
            except Exception as error:
                answer = f"Calculator error: {error}"

        elif API_KEY and BASE_URL and MODEL:
            try:
                with st.spinner("SADI AI is thinking..."):
                    answer = ask_ai(st.session_state.history)

            except Exception as error:
                answer = (
                    "AI connection failed. Check your API settings. "
                    + str(error)[:300]
                )
        else:
            answer = (
                "SADI AI is waiting for its AI Brain. "
                "Please configure the API settings first."
            )

        st.markdown(answer)

    st.session_state.history.append({
        "role": "assistant",
        "content": answer
    })


# Sidebar
with st.sidebar:
    st.title("✦ SADI AI")
    st.write("Your Personal AI Assistant")

    st.write("### Available Tools")
    st.write("- AI Chat (after API setup)")
    st.write("- Mathematical Calculator")
    st.write("- Conversation Context")

    if st.button("Clear Conversation"):
        st.session_state.history = []
        st.rerun()

    st.caption("SADI AI · Version 2.0")
