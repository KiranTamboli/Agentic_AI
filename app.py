import streamlit as st
import streamlit.components.v1 as components
import os
import glob
import json
from google import genai
from google.genai import types
from agent import get_agent_response, tool_functions

st.set_page_config(page_title="Advanced Data Agent", layout="wide")

st.title("📊 Advanced Data Agent")
st.markdown("Upload multiple files (CSV, PDF, TXT) and ask the agent to analyze, search the web, and generate interactive reports.")

# Sidebar for config and file upload
with st.sidebar:
    st.header("Configuration")
    if not os.environ.get("GEMINI_API_KEY") or os.environ.get("GEMINI_API_KEY") == "your_api_key_here":
        st.warning("⚠️ Please update .env with your actual GEMINI_API_KEY")
    else:
        st.success("API Key Found!")
        
    st.header("Workspaces")
    os.makedirs("workspace", exist_ok=True)
    existing_workspaces = [d for d in os.listdir("workspace") if os.path.isdir(os.path.join("workspace", d))]
    
    import time
    if 'default_session_name' not in st.session_state:
        st.session_state['default_session_name'] = f"session_{int(time.time())}"
        
    existing_workspaces = sorted([d for d in os.listdir("workspace") if os.path.isdir(os.path.join("workspace", d))], reverse=True)
    
    session_option = st.selectbox("Select Workspace Session", ["-- Create New Session --"] + existing_workspaces)
    
    if session_option == "-- Create New Session --":
        session_name = st.text_input("New Session Name", value=st.session_state['default_session_name'])
        active_workspace = os.path.join("workspace", session_name)
    else:
        active_workspace = os.path.join("workspace", session_option)
        # Clear the default name so it generates a new one next time they click Create New Session
        if 'default_session_name' in st.session_state:
            del st.session_state['default_session_name']
        
    os.makedirs(active_workspace, exist_ok=True)
    st.session_state['session_workspace'] = active_workspace
    
    uploaded_files = st.file_uploader("Upload files to this session", type=["csv", "pdf", "txt", "md"], accept_multiple_files=True)
    
    if uploaded_files:
        # Auto-rename new timestamp sessions to the name of the first uploaded file
        if session_option == "-- Create New Session --" and session_name == st.session_state.get('default_session_name') and session_name.startswith("session_"):
            new_name = uploaded_files[0].name.replace(".", "_") # e.g. report_pdf
            new_workspace = os.path.join("workspace", new_name)
            if not os.path.exists(new_workspace):
                try:
                    os.rename(active_workspace, new_workspace)
                    active_workspace = new_workspace
                    st.session_state['session_workspace'] = active_workspace
                    st.session_state['default_session_name'] = new_name
                    st.rerun()
                except Exception:
                    pass
                    
        for uf in uploaded_files:
            file_path = os.path.join(active_workspace, uf.name)
            with open(file_path, "wb") as f:
                f.write(uf.getbuffer())
        st.success(f"{len(uploaded_files)} files saved into {active_workspace}")
        
    # Grab all known data files in the workspace
    all_files = []
    for ext in ["*.csv", "*.pdf", "*.txt", "*.md"]:
        all_files.extend(glob.glob(os.path.join(active_workspace, ext)))
    st.session_state['current_files'] = all_files

# Initialize chat history and load saved session if workspace changed
if "messages" not in st.session_state:
    st.session_state.messages = []

if "chat_session" not in st.session_state:
    st.session_state.chat_session = None

if active_workspace:
    if 'loaded_workspace' not in st.session_state or st.session_state['loaded_workspace'] != active_workspace:
        st.session_state['loaded_workspace'] = active_workspace
        st.session_state.chat_session = None # Reset agent context
        
        convo_path = os.path.join(active_workspace, "conversation_log.json")
        if os.path.exists(convo_path):
            with open(convo_path, "r") as f:
                st.session_state.messages = json.load(f)
        else:
            st.session_state.messages = []
            
        # Reset known outputs for the new workspace
        st.session_state.known_outputs = set()
        for msg in st.session_state.messages:
            if "image" in msg: st.session_state.known_outputs.add(msg["image"])
            if "html" in msg: st.session_state.known_outputs.add(msg["html"])
            if "pdf" in msg: st.session_state.known_outputs.add(msg["pdf"])

# Function to save conversation to disk
def save_conversation(workspace_dir):
    convo_path = os.path.join(workspace_dir, "conversation_log.json")
    with open(convo_path, "w") as f:
        json.dump(st.session_state.messages, f, indent=2)

# Initialize known outputs from history (fallback if not loaded above)
if 'known_outputs' not in st.session_state:
    st.session_state.known_outputs = set()
    for msg in st.session_state.messages:
        if "image" in msg: st.session_state.known_outputs.add(msg["image"])
        if "html" in msg: st.session_state.known_outputs.add(msg["html"])
        if "pdf" in msg: st.session_state.known_outputs.add(msg["pdf"])

# Display chat messages from history on app rerun
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        if "content" in message and message["content"]:
            st.markdown(message["content"])
        if "image" in message and os.path.exists(message["image"]):
            st.image(message["image"], caption=os.path.basename(message["image"]))
        if "html" in message and os.path.exists(message["html"]):
            with open(message["html"], "r", encoding="utf-8") as f:
                components.html(f.read(), height=500, scrolling=True)
        if "pdf" in message and os.path.exists(message["pdf"]):
            st.success(f"📄 Report Generated: {os.path.basename(message['pdf'])}")

# React to user input
if prompt := st.chat_input("Ask the agent to read PDFs, analyze CSVs, or search the web..."):
    st.chat_message("user").markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    if 'current_files' not in st.session_state or not st.session_state['current_files']:
        st.error("Please upload files first or select a session!")
    else:
        file_paths = st.session_state['current_files']
        session_workspace = st.session_state['session_workspace']
        
        with st.chat_message("assistant"):
            status_placeholder = st.empty()
            status_placeholder.info("Thinking...")
            try:
                response, chat = get_agent_response(prompt, session_workspace, file_paths, st.session_state.chat_session)
                st.session_state.chat_session = chat
                
                # Process tool calls manually
                while response.function_calls:
                    for tool_call in response.function_calls:
                        name = tool_call.name
                        args = dict(tool_call.args)
                        
                        # UI Status Mapping
                        tool_msg = {
                            "write_python_script": "Agent is writing a Python script...",
                            "execute_script": "Agent is executing code...",
                            "preview_data_file": "Agent is previewing CSV data...",
                            "search_web": f"Agent is searching the web for: {args.get('query', '')}...",
                            "read_document": "Agent is reading a document...",
                            "generate_pdf_report": "Agent is compiling a PDF report..."
                        }.get(name, f"Agent is calling {name}...")
                        
                        # Update the single status box instead of stacking them
                        status_placeholder.info(tool_msg)
                        
                        # Execute the tool dynamically
                        if name in tool_functions:
                            result = tool_functions[name](**args)
                        else:
                            result = f"Unknown tool {name}"
                            
                        # LIVE RENDER: Instantly display any generated charts/reports mid-thought!
                        current_pngs = set(glob.glob(os.path.join(session_workspace, "*.png")))
                        current_htmls = set(glob.glob(os.path.join(session_workspace, "*.html")))
                        current_pdfs = set(glob.glob(os.path.join(session_workspace, "*.pdf")))
                        
                        for img in (current_pngs - st.session_state.known_outputs):
                            st.image(img, caption=os.path.basename(img))
                            st.session_state.messages.append({"role": "assistant", "image": img})
                            st.session_state.known_outputs.add(img)
                            
                        for html in (current_htmls - st.session_state.known_outputs):
                            with open(html, "r", encoding="utf-8") as f:
                                components.html(f.read(), height=500, scrolling=True)
                            st.session_state.messages.append({"role": "assistant", "html": html})
                            st.session_state.known_outputs.add(html)
                            
                        for pdf in (current_pdfs - st.session_state.known_outputs):
                            st.success(f"📄 Report Generated: {os.path.basename(pdf)}")
                            st.session_state.messages.append({"role": "assistant", "pdf": pdf})
                            st.session_state.known_outputs.add(pdf)
                            
                        # Send tool result back to model with rate-limit handling
                        import time
                        for retry in range(3):
                            try:
                                response = chat.send_message(
                                    types.Part.from_function_response(
                                        name=name,
                                        response={"result": result}
                                    )
                                )
                                break
                            except Exception as e:
                                if "429" in str(e) and retry < 2:
                                    status_placeholder.warning("Google Free Tier limit reached. Pausing for 30 seconds to recover...")
                                    time.sleep(30)
                                    status_placeholder.info(tool_msg) # restore the previous message
                                else:
                                    raise e
                
                # Remove the status box when fully done
                status_placeholder.empty()
                
                # Final text response
                text_response = response.text
                if text_response:
                    st.markdown(text_response)
                    st.session_state.messages.append({"role": "assistant", "content": text_response})
                    
                # Save the conversation automatically
                save_conversation(session_workspace)
                    
            except Exception as e:
                st.error(f"Error: {e}")
                st.session_state.messages.append({"role": "assistant", "content": f"An error occurred: {e}"})
