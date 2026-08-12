import streamlit as st
import os
import glob
import json
from google import genai
from google.genai import types
from agent import get_agent_response, preview_data_file, write_python_script, execute_script

st.set_page_config(page_title="Data Processing Agent", layout="wide")

st.title("📊 Data Processing Agent")
st.markdown("Upload a CSV file and ask the agent to analyze it or create charts.")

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
    
    selected_workspace = st.selectbox("Resume a session", ["-- Select --"] + existing_workspaces)
    uploaded_file = st.file_uploader("Or upload a new data file (CSV)", type=["csv"])
    
    active_workspace = None
    if uploaded_file:
        # Create a unique folder for this file's workspace
        folder_name = uploaded_file.name.replace(".", "_")
        active_workspace = os.path.join("workspace", folder_name)
        os.makedirs(active_workspace, exist_ok=True)
        
        file_path = os.path.join(active_workspace, uploaded_file.name)
        with open(file_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        
        st.success(f"File loaded into {active_workspace}")
        st.session_state['current_file'] = file_path
        st.session_state['session_workspace'] = active_workspace
    elif selected_workspace != "-- Select --":
        active_workspace = os.path.join("workspace", selected_workspace)
        st.session_state['session_workspace'] = active_workspace
        csvs = glob.glob(os.path.join(active_workspace, "*.csv"))
        if csvs:
            st.session_state['current_file'] = csvs[0]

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


# Function to save conversation to disk
def save_conversation(workspace_dir):
    convo_path = os.path.join(workspace_dir, "conversation_log.json")
    with open(convo_path, "w") as f:
        json.dump(st.session_state.messages, f, indent=2)

# Initialize known images from history
if 'known_images' not in st.session_state:
    st.session_state.known_images = set()
    for msg in st.session_state.messages:
        if "image" in msg:
            st.session_state.known_images.add(msg["image"])

# Display chat messages from history on app rerun
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        if "content" in message and message["content"]:
            st.markdown(message["content"])
        if "image" in message:
            # Check if file still exists
            if os.path.exists(message["image"]):
                st.image(message["image"], caption=os.path.basename(message["image"]))

# React to user input
if prompt := st.chat_input("E.g., Analyze the dataset and plot a bar chart of sales"):
    # Display user message in chat message container
    st.chat_message("user").markdown(prompt)
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": prompt})

    if 'current_file' not in st.session_state:
        st.error("Please upload a CSV file first!")
    else:
        file_path = st.session_state['current_file']
        session_workspace = st.session_state['session_workspace']
        
        full_prompt = f"The user uploaded a file at '{file_path}'.\nUser Request: {prompt}"
        
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    response, chat = get_agent_response(full_prompt, session_workspace, st.session_state.chat_session)
                    st.session_state.chat_session = chat
                    
                    # Process tool calls manually
                    while response.function_calls:
                        for tool_call in response.function_calls:
                            name = tool_call.name
                            args = dict(tool_call.args)
                            
                            # Hide the code, just show what it's doing
                            if name == "write_python_script":
                                st.info("Agent is writing the analysis script...")
                            elif name == "execute_script":
                                st.info("Agent is running the script...")
                            elif name == "preview_data_file":
                                st.info("Agent is previewing the data file...")
                            
                            # Execute the tool
                            if name == "preview_data_file":
                                result = preview_data_file(**args)
                            elif name == "write_python_script":
                                result = write_python_script(**args)
                            elif name == "execute_script":
                                result = execute_script(**args)
                            else:
                                result = f"Unknown tool {name}"
                                
                            # Send tool result back to model
                            response = chat.send_message(
                                types.Part.from_function_response(
                                    name=name,
                                    response={"result": result}
                                )
                            )
                    
                    # Final text response
                    text_response = response.text
                    if text_response:
                        st.markdown(text_response)
                        st.session_state.messages.append({"role": "assistant", "content": text_response})
                    
                    # Check if any NEW images were generated and display/save them
                    current_images = set(glob.glob(os.path.join(session_workspace, "*.png")))
                    new_images = current_images - st.session_state.known_images
                    for img in new_images:
                        st.image(img, caption=os.path.basename(img))
                        st.session_state.messages.append({"role": "assistant", "image": img})
                    st.session_state.known_images = current_images
                        
                    # Save the conversation automatically
                    save_conversation(session_workspace)
                        
                except Exception as e:
                    st.error(f"Error: {e}")
                    st.session_state.messages.append({"role": "assistant", "content": f"An error occurred: {e}"})
