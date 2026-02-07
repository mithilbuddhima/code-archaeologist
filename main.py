import os
from fastapi import FastAPI, Request, HTTPException
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from builder import build_dependency_graph
import networkx as nx
from dotenv import load_dotenv

load_dotenv()

app = FastAPI()
templates = Jinja2Templates(directory="templates")

# Global variables
REPO_GRAPH = None
CURRENT_REPO_NAME = "No Repository Loaded"

class RepoRequest(BaseModel):
    url: str

class ChatRequest(BaseModel):
    question: str

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/analyze")
async def analyze_repo_endpoint(payload: RepoRequest):
    global REPO_GRAPH, CURRENT_REPO_NAME
    
    repo_url = payload.url
    if not repo_url.startswith("http"):
        raise HTTPException(status_code=400, detail="Invalid URL")

    try:
        REPO_GRAPH = build_dependency_graph(repo_url)
        CURRENT_REPO_NAME = repo_url.split("/")[-1].replace(".git", "")
        node_count = len(REPO_GRAPH.nodes())
        return {
            "status": "success", 
            "name": CURRENT_REPO_NAME, 
            "info": f"Graph built! Found {node_count} files."
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/chat")
async def chat_endpoint(payload: ChatRequest):
    global REPO_GRAPH
    
    if REPO_GRAPH is None:
        return {"reply": "⚠️ Please analyze a repository first!"}

    user_query = payload.question.lower()
    context = ""

    # --- 1. RANKED SEARCH ALGORITHM ---
    # We don't just find matches; we SCORE them.
    # A line with "hash_password" AND "hashed" gets a higher score than just "hashed".
    
    ignore_words = {"where", "is", "the", "code", "appears", "show", "tell", "me", "related", "to", "in", "what", "how"}
    search_terms = [w for w in user_query.split() if w not in ignore_words and len(w) > 2]
    
    scored_results = [] # List of tuples: (score, filename, line_number, content)

    if search_terms:
        for node, data in REPO_GRAPH.nodes(data=True):
            code_content = data.get("code", "")
            lines = code_content.split('\n')
            
            for i, line in enumerate(lines):
                if len(line.strip()) < 5: continue # Skip empty/short lines
                
                line_lower = line.lower()
                score = 0
                
                # Calculate Score: +1 for every keyword found in this line
                for term in search_terms:
                    if term in line_lower:
                        score += 1
                
                # Bonus Score: Exact phrase match (e.g. user typed a specific variable name)
                if score > 0:
                    scored_results.append((score, node, i+1, line.strip()))

    # SORT BY SCORE (Highest relevance first)
    # This ensures the line "hashed = hash_password(...)" floats to the top!
    scored_results.sort(key=lambda x: x[0], reverse=True)
    
    # Keep top 15 best matches
    top_matches = scored_results[:15]

    if top_matches:
        context += "🔍 I FOUND THESE EXACT CODE LINES (Ranked by Relevance):\n"
        for score, fname, lnum, content in top_matches:
            context += f"File: {fname} (Line {lnum}) [Match Score {score}]: {content}\n"
        context += "\n"
    else:
        context += "No direct code matches found for your keywords.\n"

    # --- 2. TECH STACK DETECTION (Backup) ---
    tech_stack = set()
    for node, data in REPO_GRAPH.nodes(data=True):
        code = data.get("code", "")
        for line in code.split('\n')[:20]:
            if line.strip().startswith(("import ", "from ")):
                tech_stack.add(line.strip())
    
    context += "📚 DETECTED IMPORTS:\n" + "\n".join(list(tech_stack)[:15]) + "\n"

    # --- 3. THE PROMPT ---
    llm = ChatOpenAI(model="gpt-4o", temperature=0)
    prompt = ChatPromptTemplate.from_template("""
    You are a Senior Developer acting as a code search engine.
    
    SEARCH RESULTS FROM CODEBASE:
    {context}
    
    USER QUESTION: {question}
    
    INSTRUCTIONS:
    1. Look at the 'SEARCH RESULTS'. Do you see the code the user asked for?
    2. If yes, answer: "Found it in [File Name] on Line [Line Number]." and show the code.
    3. If the user asks "Where is X", and you see X in the search results, tell them exactly where.
    """)
    
    response = llm.invoke(prompt.format(
        context=context, 
        question=payload.question
    ))
    
    return {"reply": response.content}