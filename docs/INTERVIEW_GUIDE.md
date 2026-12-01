# Interview Preparation Guide — ResearchOS

## 1. System Walkthrough & Core Safeguards
- **Never Fabricates Citations**: `verify_citations` extracts `arXiv:\d{4}\.\d{4,5}`, `DOI` patterns, and `[Author, Year]` tags from draft text and validates each against verified corpus IDs/DOIs/author-years.
- **Physics Research Mode**: Extracts LaTeX equations (`$$...$$`, `\begin{equation}`, `$...$`) and boosts papers containing Hamiltonian, Lagrangian, Schrödinger, PDE, and symplectic conservation structures.
- **Hypothesis & Human Approval Gate**: Generated hypotheses carry `status="generated_hypothesis_unverified"` and `is_established_finding=False`, entering `pending_human_approval` until a researcher signs off.

## 2. Two-Minute Explanation & Resume Bullets
- Built **ResearchOS** (FastAPI, `pypdf`, BM25, React, TypeScript), a scientific research workspace supporting arXiv/OpenAlex discovery, PDF equation extraction, knowledge graphs, and BibTeX export.
- Implemented an automated **Citation Verification** engine and **Physics Research Mode** with human-in-the-loop approval gates to separate grounded literature synthesis from unverified exploratory hypotheses.
