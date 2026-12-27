from pathlib import Path

files = """
app/__init__.py
app/config.py
app/main.py
app/agents/__init__.py
app/agents/graph.py
app/agents/state.py
app/agents/nodes/__init__.py
app/agents/nodes/planner.py
app/agents/nodes/responder.py
app/agents/nodes/retriever.py
app/gateway/__init__.py
app/gateway/client.py
app/guardrails/__init__.py
app/guardrails/colang_rules.py
app/guardrails/rails.py
app/ingestion/__init__.py
app/ingestion/processor.py
app/ingestion/chunking/__init__.py
app/ingestion/chunking/splitter.py
app/ingestion/loaders/__init__.py
app/ingestion/loaders/html.py
app/ingestion/loaders/office.py
app/ingestion/loaders/pdf.py
app/ingestion/loaders/text.py
app/services/__init__.py
app/services/retrieval/__init__.py
app/services/retrieval/embedding.py
app/services/retrieval/qdrant_service.py
app/services/retrieval/ranking_service.py
"""

for name in files.split():
    path = Path(name)
    path.parent.mkdir(parents=True, exist_ok=True)  # creates the folders
    path.touch()  # creates an empty file

print("Project structure created!")