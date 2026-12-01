<p align="center"><img src="assets/banner.svg" alt="ResearchOS Banner" width="100%" /></p>
<h1 align="center">ResearchOS</h1>
<p align="center"><strong>Scientific &amp; Physics Research Workspace with arXiv/OpenAlex Discovery, PDF &amp; Equation Extraction, Strict Citation Verification, Knowledge Graphs, BibTeX Export, and Human Approval Workflow.</strong></p>

## Preview
<p align="center"><img src="assets/workspace_overview.png" alt="ResearchOS Workspace" width="100%" /></p>

## Key Features
- **arXiv & OpenAlex Discovery + Offline Physics/SciML Corpus**: Search curated verified papers (`PINNs`, `Hamiltonian Neural Networks`, `Lagrangian Neural Networks`, `Neural Quantum States`, `Transformer`, `Adam`) or toggle live `arXiv`/`OpenAlex` queries.
- **PDF Ingestion & LaTeX Equation Extraction**: Parses uploaded PDFs via `pypdf`, extracts `$$...$$`, `\begin{equation}`, and inline math, and tags `Hamiltonian`, `Lagrangian`, `Schrodinger / Quantum`, `PDE`, and `Conservation` formulations.
- **Strict Citation Verification**: Verifies `arXiv:...`, `DOI`, and `[Author, Year]` references against the verified corpus, flagging fabricated or unverified citations.
- **Physics Research Mode & Human Approval Gate**: Prioritizes physics/variational formulations, generates clearly labeled unverified exploratory hypotheses (`is_established_finding: false`), and enforces researcher approval before sign-off.
- **Paper Comparison, Knowledge Graph & BibTeX Export**.

## Architecture
```mermaid
flowchart LR
    Src["arXiv / OpenAlex / PDF Upload"] --> Parser["Equation & Physics Operator Extractor"]
    Parser --> Index["Citation-Aware BM25 Retriever"]
    Index --> Verifier["Citation Verifier & BibTeX"]
    Index --> Synth["Grounded Review & Unverified Hypotheses"]
    Synth --> HITL["Human Approval Gate"]
```

## Quick Start & Tests
```bash
pip install -e ".[dev]"
cd frontend && npm install && npm run build && cd ..
uvicorn research_os.main:app --host 127.0.0.1 --port 8005
pytest -v && python benchmarks/run_benchmarks.py
```

## Documentation
- [PRD](docs/PRD.md) · [Architecture](docs/ARCHITECTURE.md) · [Interview Guide](docs/INTERVIEW_GUIDE.md)
