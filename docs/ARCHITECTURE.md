# System Architecture — ResearchOS

```text
arXiv Atom API / OpenAlex REST / Uploaded PDF (pypdf) / Offline Corpus
        │
        ▼
Ingestion & Equation Extractor (parser.py)
  ├── Section chunker + Metadata normalizer
  └── LaTeX & Physics Operator Extractor (Hamiltonian, Lagrangian, PDEs)
        │
        ├──► Hybrid Citation-Aware Retriever (retriever.py: Cosine + BM25 RRF)
        ├──► Knowledge Graph Builder (graph.py: Paper <-> Concept <-> Equation)
        ├──► Citation Verifier & BibTeX Exporter (verifier.py)
        └──► Hypothesis & Physics Gap Generator (synthesis.py -> Human Approval Queue)
        │
        ▼
FastAPI Server (main.py) + React/TypeScript Research Workspace
```
