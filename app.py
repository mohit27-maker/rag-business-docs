import sys
sys.path.insert(0, "src")
import streamlit as st
from answer import answer

st.set_page_config(page_title="IT Annual Reports Q&A", layout="wide")
st.title("Annual Report Q&A: Indian IT services")
st.caption("Answers only from the 6 uploaded reports. Check the sources below each answer.")

with st.sidebar:
    k = st.slider("Top-k chunks", 2, 10, 4)
    company = st.selectbox("Company filter", ["All", "infosys", "tcs", "wipro", "hcltech", "techm"])
    year = st.selectbox("Year filter", ["All", "FY26", "FY25"])

if "history" not in st.session_state:
    st.session_state.history = []

for msg in st.session_state.history:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("chunks"):
            with st.expander("Sources used"):
                for c in msg["chunks"]:
                    st.markdown(f"**{c['source']}, p{c['page']}** (score {c['score']:.3f})")
                    st.text(c["text"])

q = st.chat_input("Ask a question about the reports")
if q:
    st.session_state.history.append({"role": "user", "content": q})
    with st.chat_message("user"):
        st.markdown(q)
    with st.chat_message("assistant"):
        with st.spinner("Searching..."):
            text, chunks = answer(
                q, k=k,
                company=None if company == "All" else company,
                fiscal_year=None if year == "All" else year,
            )
        st.markdown(text)
        with st.expander("Sources used"):
            for c in chunks:
                st.markdown(f"**{c['source']}, p{c['page']}** (score {c['score']:.3f})")
                st.text(c["text"])
    st.session_state.history.append({"role": "assistant", "content": text, "chunks": chunks})