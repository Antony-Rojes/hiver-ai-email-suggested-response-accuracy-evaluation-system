"""
Streamlit Web UI for Hiver AI Email Response Generator & Accuracy Evaluation Engine.
Provides an interactive dashboard to select/paste customer emails, generate suggested responses via RAG,
and view real-time multi-dimensional accuracy scores.
"""

import json
import os
import streamlit as st
from dataset.generate_dataset import generate_full_dataset
from generator.response_generator import EmailResponseGenerator
from evaluator.metrics import MetricsCalculator

st.set_page_config(
    page_title="Hiver AI Email Generator & Evaluator",
    page_icon="📧",
    layout="wide"
)

st.title("📧 Hiver — AI Email Suggested-Response & Accuracy Engine")
st.markdown("Generative AI response suggestion grounded in past email history with real-time accuracy evaluation.")

# Load dataset
@st.cache_data
def load_data():
    dataset_path = "dataset/sample_dataset.json"
    if not os.path.exists(dataset_path):
        generate_full_dataset(dataset_path)
    with open(dataset_path, "r", encoding="utf-8") as f:
        return json.load(f)

dataset = load_data()
generator = EmailResponseGenerator()

# Sidebar Ticket Selector
st.sidebar.header("📥 Select Incoming Email")
ticket_options = [f"{t['id']} — {t['category']}" for t in dataset]
selected_option = st.sidebar.selectbox("Choose sample ticket from dataset:", ticket_options)
selected_idx = ticket_options.index(selected_option)
selected_ticket = dataset[selected_idx]

st.sidebar.markdown("---")
st.sidebar.markdown("### ⚙️ Engine Options")
api_key = st.sidebar.text_input("OpenAI / Gemini API Key (Optional)", type="password")
if api_key:
    generator.api_key = api_key

# Main Content Layout
col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("📥 Incoming Customer Email")
    customer_email_text = st.text_area(
        "Email Content",
        value=selected_ticket.get("incoming_email", ""),
        height=200
    )
    category = st.text_input("Category", value=selected_ticket.get("category", "General"))
    target_tone = st.selectbox(
        "Target Tone",
        ["Empathetic & Reassuring", "Apologetic & Direct", "Technical & Concise", "Professional & Consultative", "Clear & Helpful"],
        index=0
    )
    
    generate_btn = st.button("🚀 Generate Suggested Reply", type="primary")

if generate_btn or customer_email_text:
    ticket_payload = {
        "id": selected_ticket.get("id", "CUSTOM-001"),
        "category": category,
        "incoming_email": customer_email_text,
        "historical_reply": selected_ticket.get("historical_reply", ""),
        "key_facts": selected_ticket.get("key_facts", []),
        "target_tone": target_tone
    }

    # Generate response
    response = generator.generate_reply(ticket_payload)

    # Evaluate response accuracy against ground truth
    scores = MetricsCalculator.evaluate_response(
        generated_body=response.body,
        reference_reply=selected_ticket.get("historical_reply", ""),
        expected_facts=selected_ticket.get("key_facts", []),
        kb_context=selected_ticket.get("historical_reply", ""),
        target_tone=target_tone
    )

    with col2:
        st.subheader("🤖 AI Suggested Reply & Grounding")
        st.text_input("Subject Line", value=response.subject)
        st.text_area("Suggested Email Body", value=response.body, height=220)
        
        st.markdown("**Action Items:**")
        st.json(response.action_items)

        st.caption(f"Grounding Pairs Used: {response.retrieved_examples_used} | Mode: {response.generation_mode}")

    st.markdown("---")
    st.subheader("📊 Real-Time Accuracy & Quality Evaluation")

    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric("Overall Accuracy", f"{scores['overall_accuracy_score']}%")
    m2.metric("Fact Coverage (40%)", f"{scores['fact_coverage_score']}%")
    m3.metric("Semantic Intent (30%)", f"{scores['semantic_similarity_score']}%")
    m4.metric("Tone & Etiquette (15%)", f"{scores['tone_politeness_score']}%")
    m5.metric("Safety & Grounding (15%)", f"{scores['safety_groundedness_score']}%")

    if selected_ticket.get("historical_reply"):
        with st.expander("🔍 View Gold-Standard Reference Reply"):
            st.write(selected_ticket["historical_reply"])
