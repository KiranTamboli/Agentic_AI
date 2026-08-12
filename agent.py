import os
import subprocess
import pandas as pd
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()

client = genai.Client()

def preview_data_file(filepath: str) -> str:
    """Reads the first 5 rows and column names of a CSV file to understand its structure."""
    try:
        df = pd.read_csv(filepath)
        summary = f"Columns: {list(df.columns)}\n\nFirst 5 rows:\n{df.head().to_string()}"
        return summary
    except Exception as e:
        return f"Error reading file: {str(e)}"

def write_python_script(code: str, filepath: str) -> str:
    """Writes the generated python code to the specified filepath."""
    try:
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, "w") as f:
            f.write(code)
        return f"Script saved to {filepath} successfully."
    except Exception as e:
        return f"Error saving script: {str(e)}"

def execute_script(filepath: str) -> str:
    """Executes the python script and returns the standard output and standard error."""
    try:
        result = subprocess.run(["python", filepath], capture_output=True, text=True, timeout=30)
        output = f"STDOUT:\n{result.stdout}\n\nSTDERR:\n{result.stderr}"
        return output
    except Exception as e:
        return f"Execution error: {str(e)}"

preview_tool = types.FunctionDeclaration(
    name="preview_data_file",
    description="Reads the first 5 rows and column names of a CSV file.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "filepath": types.Schema(type=types.Type.STRING, description="The path to the CSV file.")
        },
        required=["filepath"]
    )
)

write_tool = types.FunctionDeclaration(
    name="write_python_script",
    description="Writes the generated python code to the specified filepath. Use this to create analysis scripts.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "code": types.Schema(type=types.Type.STRING, description="The complete Python code string."),
            "filepath": types.Schema(type=types.Type.STRING, description="The file path to save the script (e.g. workspace/my_data/script.py).")
        },
        required=["code", "filepath"]
    )
)

execute_tool = types.FunctionDeclaration(
    name="execute_script",
    description="Executes the python script saved at the filepath and returns the output.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "filepath": types.Schema(type=types.Type.STRING, description="The path to the script to execute.")
        },
        required=["filepath"]
    )
)

agent_tools = [types.Tool(function_declarations=[preview_tool, write_tool, execute_tool])]

def get_agent_response(prompt: str, workspace_dir: str, chat=None):
    """Initializes the chat and sends a message, handling tool calls."""
    if chat is None:
        chat = client.chats.create(
            model="gemini-flash-lite-latest",
            config=types.GenerateContentConfig(
                tools=agent_tools,
                temperature=0
            )
        )
        
    full_prompt = f"You are a Data Processing Agent. Your goal is to analyze data, write python scripts to generate charts, and execute those scripts.\nIMPORTANT: Save ALL your scripts and ANY generated chart images (like .png) exclusively inside this directory: '{workspace_dir}'.\n\nUser Request: {prompt}"
    
    response = chat.send_message(full_prompt)
    return response, chat
