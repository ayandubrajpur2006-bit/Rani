import streamlit as st
import google.generativeai as genai

# Page configuration
st.set_page_config(page_title="WBJEE & JENPAS AI Tutor", page_icon="🎓")

# Sidebar for API Key
with st.sidebar:
    st.title("Settings")
    api_key = st.text_input("Enter Gemini API Key:", type="password")
    st.info("Get your API key from [Google AI Studio](https://aistudio.google.com/)")
    
    # Clear Chat Button
    if st.button("Clear Chat History"):
        st.session_state.messages = []
        st.rerun()

st.title("🎓 WBJEE & JENPAS AI Tutor")
st.caption("Strategic Prep using the 80/20 Rule & Math Shortcuts")

# Initialize Chat History
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display Chat History
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# System Instruction
SYSTEM_PROMPT = (
    "You are a helpful AI tutor for a student preparing for WBJEE and JENPAS UG exams. "
    "Use the 80/20 rule to explain concepts, focusing on the 20% of topics that yield 80% of the marks. "
    "Provide mathematical shortcuts, quick estimation techniques, and time-saving tricks for physics and chemistry."
)

# Chat Input
if prompt := st.chat_input("Ask a concept or problem..."):
    # Check for API Key
    if not api_key:
        st.error("Please enter your Gemini API Key in the sidebar.")
        st.stop()

    # Configure Gemini
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel(
        model_name="gemini-1.5-flash",
        system_instruction=SYSTEM_PROMPT
    )

    # Display user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Generate Streaming Response
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        full_response = ""
        
        # Format history for Gemini (excluding system prompt as it's set in model config)
        history = [
            {"role": "user" if m["role"] == "user" else "model", "parts": [m["content"]]}
            for m in st.session_state.messages[:-1]
        ]
        
        chat_session = model.start_chat(history=history)
        
        try:
            response = chat_session.send_message(prompt, stream=True)
            
            for chunk in response:
                full_response += chunk.text
                message_placeholder.markdown(full_response + "▌")
            
            message_placeholder.markdown(full_response)
            st.session_state.messages.append({"role": "assistant", "content": full_response})
            
        except Exception as e:
            st.error(f"An error occurred: {e}")
          
