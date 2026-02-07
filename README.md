# 🦕 CodeArchaeologist
### AI-Powered Legacy Code Analysis & Documentation Assistant

![Project Status](https://img.shields.io/badge/Status-Prototype-green)
![Python Version](https://img.shields.io/badge/Python-3.10%2B-blue)
![Tech Stack](https://img.shields.io/badge/AI-LangChain%20%7C%20NetworkX%20%7C%20FastAPI-orange)

## 📖 Overview
**CodeArchaeologist** is an internal developer tool designed to automate the understanding of complex legacy codebases. Instead of manually reading thousands of lines of code, developers can simply paste a GitHub URL. The tool:
1.  **Clones** the repository securely.
2.  **Maps** the entire dependency structure into a mathematical graph.
3.  **Identifies** critical "God Files" and high-risk modules.
4.  **Answers** natural language questions (e.g., *"Where is the auth logic?"*) by scanning the actual code.

## 🚀 Key Features
* **🕸️ Automated Dependency Graphing:** Instantly visualizes how files connect (imports/dependencies) using `NetworkX`.
* **🔍 Ranked Code Search:** A "Google-style" search engine that finds exact code snippets based on relevance scoring.
* **🤖 AI Architect Assistant:** Uses GPT-4o (via LangChain) to explain the code structure and potential risks of refactoring.
* **📊 Risk Assessment:** Automatically flags files with high coupling (too many connections) as "Critical."

## 🏗️ Architecture
The system follows a Retrieval-Augmented Generation (RAG) pipeline on Graph Data:
1.  **Ingest:** `gitpython` clones the repo to a temporary sandbox.
2.  **Graph Build:** `networkx` parses AST (Abstract Syntax Trees) to build a directed graph of imports.
3.  **Search:** A custom ranking algorithm scans file content for user keywords.
4.  **Synthesis:** The LLM receives the Graph Context + Code Snippets to generate an accurate answer.

## 🛠️ Tech Stack
* **Backend:** Python 3.10, FastAPI
* **Graph Logic:** NetworkX
* **AI/LLM:** LangChain, OpenAI GPT-4o
* **Frontend:** HTML5, TailwindCSS, Jinja2
* **Utilities:** GitPython, Uvicorn

## ⚡ Installation & Setup

1.  **Clone this repository**
    ```bash
    git clone [https://github.com/yourusername/CodeArchaeologist.git](https://github.com/yourusername/CodeArchaeologist.git)
    cd CodeArchaeologist
    ```

2.  **Create a Virtual Environment**
    ```bash
    python3 -m venv venv
    source venv/bin/activate  # On Windows: venv\Scripts\activate
    ```

3.  **Install Dependencies**
    ```bash
    pip install -r requirements.txt
    ```
    *(Note: Ensure `git` is installed on your system)*

4.  **Set up Environment Variables**
    Create a `.env` file in the root directory:
    ```env
    OPENAI_API_KEY=sk-proj-your-key-here
    ```

## 🏃‍♂️ Usage

1.  **Start the Server**
    ```bash
    uvicorn main:app
    ```

2.  **Access the Dashboard**
    Open your browser to: `http://localhost:8000`

3.  **Analyze a Repo**
    * Paste a public GitHub URL (e.g., `https://github.com/psf/requests`).
    * Click **Analyze**.
    * Ask questions like:
        * *"What is the most critical file?"*
        * *"Where is the database connection string?"*
        * *"What happens if I delete utils.py?"*

## 🔮 Future Enhancements
* [ ] Support for Private Repositories (SSH/Token auth).
* [ ] Visual Graph Rendering (Interactive D3.js chart).
* [ ] Support for JavaScript/TypeScript dependency mapping.

---
*Built as a Capstone Project for Wireapps