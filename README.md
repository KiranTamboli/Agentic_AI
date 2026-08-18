# Agentic AI - Data Processing Agent

An autonomous Data Processing Agent built using Python, Streamlit, and the Google Gemini API (via `google-genai`). 

Unlike standard RAG (Retrieval-Augmented Generation) applications that just read and summarize text, this is an **Action-Oriented Agent**. It can autonomously write Python code, execute it locally to perform complex data analysis on CSV files, and generate visualization charts in real-time.

## 🚀 How it Works

1. **Upload Data:** You upload a CSV file via the Streamlit web interface.
2. **Dedicated Workspace:** The app automatically creates a secure, isolated folder in the `workspace/` directory just for that file.
3. **Agent Reasoning:** When you submit a prompt (e.g., "Analyze the sales trends and plot a bar chart"), the Gemini model uses its reasoning capabilities to determine what actions to take.
4. **Tool Execution:** The agent natively calls three custom Python tools:
   *   `preview_data_file`: Reads the column names and first few rows to understand the data structure.
   *   `write_python_script`: Writes a complete Python script (using Pandas and Matplotlib) based on its findings.
   *   `execute_script`: Runs the script locally, reads the output, catches errors, and saves generated `.png` graphs directly to the workspace.
5. **Stateful UI:** All chat logs and generated graphs are automatically saved to `conversation_log.json` inside the specific workspace folder, allowing you to reload and resume past sessions seamlessly.

## 🛠️ Prerequisites

* Python 3.10+
* A free Gemini API Key from [Google AI Studio](https://aistudio.google.com/)

## 💻 How to Run Locally

**1. Clone the repository and navigate into the folder:**
```bash
git clone https://github.com/KiranTamboli/Agentic_AI.git
cd Agentic_AI
```

**2. Set up a Python Virtual Environment:**
```bash
python -m venv venv
# On Windows:
.\venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate
```

**3. Install Dependencies:**
```bash
pip install -r requirements.txt
```

**4. Add your API Key:**
Create a file named `.env` in the root directory (this file is ignored by git for security) and add your API key:
```env
GEMINI_API_KEY=your_actual_api_key_here
```

**5. Start the Application:**
```bash
streamlit run app.py
```

## 🐙 How to Push Updates to GitHub

If you make modifications to the code, you can save and push your changes to GitHub using these commands:

```bash
# Add all new changes (the .gitignore ensures your .env API key is kept safe)
git add .

# Commit the changes with a message
git commit -m "Update: Added new features"

# Push to your main branch
git push origin main
```
