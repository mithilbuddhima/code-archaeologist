import os
import git
import shutil
from langchain_community.document_loaders import TextLoader

# We will clone repos into this temporary folder
REPO_PATH = "./temp_repo"

def clone_repository(repo_url: str):
    """
    Deletes old temp files and clones a fresh copy of the repo.
    """
    if os.path.exists(REPO_PATH):
        shutil.rmtree(REPO_PATH)
    
    print(f"🕵️‍♂️ Cloning {repo_url}...")
    git.Repo.clone_from(repo_url, REPO_PATH)
    print("✅ Clone complete.")

# UPDATE THIS FUNCTION IN ingest.py

def load_code_files():
    """
    Walks through the folder and loads code files, IGNORING junk folders.
    """
    documents = []
    allowed_extensions = {".py", ".js", ".ts", ".html", ".css", ".java", ".cpp"}
    
    # 🛑 STOP LIST: Folders to completely ignore
    ignore_folders = {
        ".git", "venv", "env", ".venv", "node_modules", 
        "__pycache__", "dist", "build", ".idea", ".vscode"
    }
    
    print("📂 Scanning files...")
    for root, dirs, files in os.walk(REPO_PATH):
        # 1. SMART FILTER: Remove junk folders from the search list
        # We modify 'dirs' in-place so os.walk skips them entirely
        dirs[:] = [d for d in dirs if d not in ignore_folders]
            
        for file in files:
            file_ext = os.path.splitext(file)[1]
            if file_ext in allowed_extensions:
                file_path = os.path.join(root, file)
                try:
                    loader = TextLoader(file_path, encoding="utf-8")
                    docs = loader.load()
                    for doc in docs:
                        doc.metadata["source"] = file_path.replace(REPO_PATH, "")
                    documents.extend(docs)
                except Exception as e:
                    print(f"⚠️ Could not read {file}: {e}")
                    
    print(f"✅ Loaded {len(documents)} clean code files.")
    return documents

# --- TEST IT ---
if __name__ == "__main__":
    # Let's test with a small, public repo (e.g., a simple calculator or flask app)
    test_url = "https://github.com/pallets/flask-website" 
    
    clone_repository(test_url)
    docs = load_code_files()
    
    # Show what we found
    for doc in docs[:3]: # Print first 3 files
        print(f"\n--- FILE: {doc.metadata['source']} ---")
        print(doc.page_content[:200] + "...") # Show first 200 chars