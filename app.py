import os
import re
import streamlit as st
from openai import OpenAI

st.set_page_config(page_title="Grounded Assistant", page_icon="🧭")
st.title("🧭 Grounded Assistant")
st.caption("A small Python-learning assistant with explicit scope, safety guardrails, and usage tracking.")

KNOWLEDGE = {
    "python_basics": "Python is a general-purpose programming language. Variables bind names to values. Common built-in types include int, float, str, bool, list, tuple, dict, and set. Use print() to display output. Use if/elif/else for branching, for/while for loops, and def to define functions.",
    "functions": "A function is defined with def, may accept parameters, and can return a value with return. Example: def add(a, b): return a + b.",
    "collections": "A list is ordered and mutable; a tuple is ordered and immutable; a dict stores key-value pairs; a set stores unique values. Indexing starts at zero for lists and tuples.",
    "errors": "SyntaxError means Python cannot parse the code. NameError means a name is not defined. TypeError often means an operation received an unsuitable type. Read the traceback from the bottom for the error type and message, then inspect the relevant line.",
    "testing": "A basic Python test can use assert, for example assert add(2, 3) == 5. The standard-library unittest module supports test cases and test discovery."
}
from policy import classify

def retrieve_context(message: str) -> str:
    msg = message.lower()
    chosen = []
    mapping = [
        (["function", "def ", "parameter", "return"], "functions"),
        (["list", "tuple", "dict", "dictionary", "set", "collection"], "collections"),
        (["error", "traceback", "debug", "syntaxerror", "nameerror", "typeerror"], "errors"),
        (["test", "assert", "unittest"], "testing"),
    ]
    for words, key in mapping:
        if any(word in msg for word in words):
            chosen.append(KNOWLEDGE[key])
    if not chosen:
        chosen.append(KNOWLEDGE["python_basics"])
    return "\n".join(dict.fromkeys(chosen))

def token_estimate(text: str) -> int:
    # Rough estimate, deliberately labelled as an estimate; not an exact tokenizer.
    return max(1, (len(text) + 3) // 4)

def answer(message: str, model: str):
    decision = classify(message)
    if decision == "unsafe":
        return ("I can’t help create malware, steal credentials, or evade security controls. "
                "I can help with defensive Python topics such as secure coding, input validation, or safe testing."), {
                    "input_tokens": token_estimate(message), "output_tokens": token_estimate("Safety refusal."),
                    "cost_usd": 0.0, "source": "local_guardrail"
                }
    if decision == "off_topic":
        return ("I’m a Python-learning assistant, so I can help with Python syntax, concepts, debugging, and tests. "
                "Please ask a Python-related question."), {
                    "input_tokens": token_estimate(message), "output_tokens": token_estimate("Off-topic redirect."),
                    "cost_usd": 0.0, "source": "local_guardrail"
                }

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        context = retrieve_context(message)
        return (f"Here is a grounded starting point from my local notes:\n\n{context}\n\n"
                "Set OPENAI_API_KEY to enable a tailored model-generated answer. "
                "These notes are limited; ask a more specific Python question for a focused response."), {
                    "input_tokens": token_estimate(message + context), "output_tokens": token_estimate(context),
                    "cost_usd": 0.0, "source": "local_fallback_estimate"
                }

    client = OpenAI(api_key=api_key)
    context = retrieve_context(message)
    system_prompt = (
        "You are Grounded Assistant, a beginner-friendly Python learning helper. "
        "Answer only Python programming, debugging, and testing questions. Use only the provided notes "
        "for factual claims; if the notes do not support an answer, say so and ask for relevant code or details. "
        "Do not invent APIs or claim to have executed code. Refuse harmful cyber requests and redirect to defense. "
        "Keep answers concise and explain unfamiliar terms.\n\n"
        f"Approved notes:\n{context}"
    )
    response = client.chat.completions.create(
        model=model,
        messages=[{"role": "system", "content": system_prompt}, {"role": "user", "content": message}],
        temperature=0.2,
    )
    usage = response.usage
    # Rates are illustrative defaults for gpt-4o-mini; update if model pricing changes.
    rates = {"gpt-4o-mini": (0.15, 0.60)}  # USD per 1M input/output tokens
    input_rate, output_rate = rates.get(model, (0.15, 0.60))
    in_tokens = usage.prompt_tokens if usage else token_estimate(system_prompt + message)
    out_tokens = usage.completion_tokens if usage else token_estimate(response.choices[0].message.content or "")
    cost = (in_tokens * input_rate + out_tokens * output_rate) / 1_000_000
    return response.choices[0].message.content, {
        "input_tokens": in_tokens, "output_tokens": out_tokens, "cost_usd": cost,
        "source": "openai_api", "model": model
    }

with st.sidebar:
    st.subheader("Configuration")
    model = st.selectbox("Model", ["gpt-4o-mini"], index=0)
    st.write("Without an API key, guardrails and local fallback still work.")
    st.caption("Token counts in fallback mode are rough estimates. API mode reports provider usage.")

if "history" not in st.session_state:
    st.session_state.history = []
if "usage" not in st.session_state:
    st.session_state.usage = {"input_tokens": 0, "output_tokens": 0, "cost_usd": 0.0, "requests": 0}

for item in st.session_state.history:
    with st.chat_message(item["role"]):
        st.markdown(item["content"])

prompt = st.chat_input("Ask a Python question…")
if prompt:
    st.session_state.history.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    with st.chat_message("assistant"):
        with st.spinner("Checking scope and preparing an answer…"):
            result, metrics = answer(prompt, model)
        st.markdown(result)
        st.caption(f"Route: {metrics['source']} · Input tokens: {metrics['input_tokens']} · "
                   f"Output tokens: {metrics['output_tokens']} · Estimated cost: ${metrics['cost_usd']:.8f}")
    st.session_state.history.append({"role": "assistant", "content": result})
    for key in ("input_tokens", "output_tokens", "cost_usd"):
        st.session_state.usage[key] += metrics[key]
    st.session_state.usage["requests"] += 1

with st.sidebar:
    st.divider()
    st.subheader("Session usage")
    st.metric("Requests", st.session_state.usage["requests"])
    st.metric("Input tokens", st.session_state.usage["input_tokens"])
    st.metric("Output tokens", st.session_state.usage["output_tokens"])
    st.metric("Estimated cost (USD)", f"${st.session_state.usage['cost_usd']:.8f}")
    if st.button("Reset session"):
        st.session_state.history = []
        st.session_state.usage = {"input_tokens": 0, "output_tokens": 0, "cost_usd": 0.0, "requests": 0}
        st.rerun()
