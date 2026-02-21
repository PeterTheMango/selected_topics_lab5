import streamlit as st
import os
from mistralai import Mistral, UserMessage

# --- Streamlit UI ---
st.set_page_config(page_title="Customer Support Chatbot", page_icon="🏦")
st.title("🏦 Bank Customer Support Chatbot")
st.markdown("Powered by Mistral AI — Classify inquiries, get support responses, and summarize text.")

# --- API Key Input ---
if "api_key" not in st.session_state:
    st.session_state.api_key = None

if not st.session_state.api_key:
    st.info("Please enter your Mistral API key to get started. Get one at https://mistral.ai/")
    key_input = st.text_input("Mistral API Key:", type="password")
    if st.button("Save API Key"):
        if key_input:
            st.session_state.api_key = key_input
            st.rerun()
        else:
            st.warning("Please enter a valid API key.")
    st.stop()

API_KEY = st.session_state.api_key

# --- Functions ---
def mistral_chat(user_message, model="mistral-large-latest"):
    """Send a message to Mistral and return the response."""
    client = Mistral(api_key=API_KEY)
    messages = [UserMessage(content=user_message)]
    chat_response = client.chat.complete(model=model, messages=messages)
    return chat_response.choices[0].message.content

def classify_inquiry(inquiry):
    """Classify a customer inquiry into a predefined category."""
    prompt = f"""
    You are a bank customer service bot.
    Your task is to assess customer intent and categorize the customer
    inquiry into one of the following predefined categories:

    card arrival
    change pin
    exchange rate
    country support
    cancel transfer
    charge dispute

    If the text doesn't fit into any of the above categories,
    classify it as:
    customer service

    You will only respond with the predefined category.
    Do not provide explanations or notes.

    Inquiry: {inquiry}
    Category:
    """
    return mistral_chat(prompt).strip()

def generate_response(inquiry, category):
    """Generate a helpful customer support response based on the category."""
    prompt = f"""
    You are a friendly and professional bank customer service bot.
    A customer has sent the following inquiry, which has been classified
    as \"{category}\".

    Customer Inquiry: {inquiry}

    Please provide a helpful, clear, and concise response addressing
    the customer's concern. Be friendly and professional.
    Sign off as \"Bank Customer Support\".
    """
    return mistral_chat(prompt)

def summarize_text(text):
    """Summarize a given text."""
    prompt = f"""
    Summarize the following text in clear and concise language.
    Highlight the key points and themes.

    Text: {text}
    """
    return mistral_chat(prompt)

# --- Main App (only shown after API key is saved) ---
st.sidebar.success("API Key saved ✅")
if st.sidebar.button("Reset API Key"):
    st.session_state.api_key = None
    st.rerun()

tab1, tab2, tab3 = st.tabs(["💬 Chat Support", "📊 Classify Inquiry", "📝 Summarize"])

with tab1:
    st.subheader("Chat with Customer Support")
    if "messages" not in st.session_state:
        st.session_state.messages = []

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    if user_input := st.chat_input("Type your question here..."):
        st.session_state.messages.append({"role": "user", "content": user_input})
        with st.chat_message("user"):
            st.markdown(user_input)

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                category = classify_inquiry(user_input)
                response = generate_response(user_input, category)
                st.caption(f"Category: **{category}**")
                st.markdown(response)

        st.session_state.messages.append({"role": "assistant", "content": f"*Category: {category}*\n\n{response}"})

with tab2:
    st.subheader("Classify a Customer Inquiry")
    inquiry_input = st.text_area("Enter a customer inquiry to classify:", height=100)
    if st.button("Classify", key="classify_btn"):
        if inquiry_input:
            with st.spinner("Classifying..."):
                category = classify_inquiry(inquiry_input)
            st.success(f"**Category:** {category}")
        else:
            st.warning("Please enter an inquiry.")

with tab3:
    st.subheader("Summarize Text")
    text_input = st.text_area("Paste text to summarize:", height=200)
    if st.button("Summarize", key="summarize_btn"):
        if text_input:
            with st.spinner("Summarizing..."):
                summary = summarize_text(text_input)
            st.markdown("### Summary")
            st.markdown(summary)
        else:
            st.warning("Please enter some text.")