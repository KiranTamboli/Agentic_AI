import os
import subprocess
from google.genai import types

def write_python_script(code: str, filepath: str) -> str:
    """Writes the generated python code to the specified filepath."""
    try:
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, "w", encoding='utf-8') as f:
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
    except subprocess.TimeoutExpired:
         return "Error: Script execution timed out after 30 seconds."
    except Exception as e:
        return f"Execution error: {str(e)}"

write_tool = types.FunctionDeclaration(
    name="write_python_script",
    description="Writes the generated python code to the specified filepath. Use this to create analysis scripts.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "code": types.Schema(type=types.Type.STRING, description="The complete Python code string."),
            "filepath": types.Schema(type=types.Type.STRING, description="The file path to save the script (e.g. workspace/.../script.py).")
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
