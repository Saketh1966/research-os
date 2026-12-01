# Product Requirements Document (PRD) — ResearchOS

## 1. Problem Statement
Scientists and AI researchers face two critical bottlenecks when synthesizing literature:
1. **Citation Hallucination & Unverified Claims**: Generic LLMs fabricate paper titles, DOIs, and experimental findings, or conflate tentative hypotheses with established results.
2. **Equation & Domain Blindness**: Standard RAG pipelines strip mathematical structure (Hamiltonians, differential operators, scaling laws) and lack human-in-the-loop verification before exporting BibTeX or literature reviews.

## 2. Core Features
- **arXiv & OpenAlex Discovery**: Live REST/Atom search adapters plus a curated offline Physics & AI benchmark corpus for zero-cost reproducible workflows.
- **PDF Ingestion & Equation Extraction**: Extracts text via `pypdf`, splits section chunks, and parses LaTeX display/inline equations and physical operators.
- **Citation Verification Engine**: Checks claims and reference keys against the verified paper store (`VERIFIED` vs `UNVERIFIED`), refusing to invent citations.
- **Knowledge Graph & Paper Comparison**: Maps Paper <-> Concept <-> Equation <-> Author links and generates side-by-side comparison matrices.
- **Physics Research Mode**: Detects variational/quantum/electrodynamic/statistical-mechanics formulations and highlights theoretical vs experimental gaps.
- **Hypothesis & Gap Explorer + Human Approval Gate**: Generated hypotheses carry mandatory `unverified_hypothesis` disclaimers and enter a `pending_approval` queue requiring researcher sign-off prior to export.
- **BibTeX Export**: Deterministic `@article` / `@misc` BibTeX generation strictly from verified metadata.
