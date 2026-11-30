import streamlit as st
from agent import run_agent

st.set_page_config(page_title="Research Assistant Agent", page_icon="🔎")
st.title("🔎 Research Assistant Agent")
st.caption("Ask a question. The agent searches the web, reads pages, and answers with sources.")

# Streamlit reruns this script on every interaction, so keep state in session_state
if "messages" not in st.session_state:
    st.session_state.messages = []  # what we display
    st.session_state.memory = []    # what the agent remembers

with st.sidebar:
    if st.button("New chat"):
        st.session_state.messages = []
        st.session_state.memory = []
        st.rerun()

for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])

question = st.chat_input("Ask a research question...")
if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.status("Researching...", expanded=True) as status:

            def show_step(name, args):
                st.write(f"🔧 `{name}` {args}")

            answer, st.session_state.memory = run_agent(
                question, st.session_state.memory, on_step=show_step
            )
            status.update(label="Done", state="complete", expanded=False)
        st.markdown(answer)

    st.session_state.messages.append({"role": "assistant", "content": answer})