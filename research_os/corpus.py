"""Curated Physics & Scientific ML paper store plus live arXiv & OpenAlex REST clients."""

from __future__ import annotations

import xml.etree.ElementTree as ET

import httpx

from research_os.models import PaperRecord


def builtin_verified_papers() -> list[PaperRecord]:
    """Canonical verified Physics & Scientific ML papers with real arXiv IDs and equations."""
    return [
        PaperRecord(
            id="arxiv:1711.10561",
            title="Physics-informed neural networks: A deep learning framework for solving forward and inverse problems involving nonlinear partial differential equations",
            authors=["Maziar Raissi", "Paris Perdikaris", "George Em Karniadakis"],
            year=2019,
            venue="Journal of Computational Physics",
            arxiv_id="1711.10561",
            doi="10.1016/j.jcp.2018.10.045",
            domain="scientific_ml",
            abstract=(
                "We introduce physics-informed neural networks (PINNs) trained to solve supervised learning tasks "
                "while respecting any given laws of physics described by general nonlinear partial differential equations."
            ),
            full_text=(
                "Consider PDEs of the form u_t + N[u; lambda] = 0. By differentiating neural network u_theta(t, x) via "
                "automatic differentiation, the residual f = u_t + N[u] is minimized alongside boundary and initial data: "
                "$$\\mathcal{L} = \\mathcal{L}_u + \\mathcal{L}_f, \\quad f := \\partial_t u + \\mathcal{N}[u]$$. "
                "Applications include Schrodinger equation $i \\psi_t + \\frac{1}{2} \\psi_{xx} + |\\psi|^2 \\psi = 0$ and Navier-Stokes."
            ),
            concepts=["PINNs", "Partial Differential Equations", "Automatic Differentiation", "Schrodinger Equation", "Inverse Problems"],
        ),
        PaperRecord(
            id="arxiv:1906.01563",
            title="Hamiltonian Neural Networks",
            authors=["Samuel Greydanus", "Misko Dzamba", "Jason Yosinski"],
            year=2019,
            venue="NeurIPS",
            arxiv_id="1906.01563",
            domain="physics",
            abstract=(
                "We draw inspiration from Hamiltonian mechanics to train neural networks that learn and respect exact "
                "conservation laws directly from physical observations."
            ),
            full_text=(
                "Instead of predicting state derivatives directly, the network parameterizes scalar Hamiltonian $H_\\theta(q, p)$ "
                "and integrates Hamilton's symplectic equations: $$\\frac{dq}{dt} = \\frac{\\partial H}{\\partial p}, \\quad \\frac{dp}{dt} = -\\frac{\\partial H}{\\partial q}$$. "
                "Because symplectic vector fields preserve phase-space volume (Liouville's theorem), energy drift stays bounded over long trajectories."
            ),
            concepts=["Hamiltonian Mechanics", "Conservation Laws", "Symplectic Integration", "Phase Space", "Energy Conservation"],
        ),
        PaperRecord(
            id="arxiv:2003.04630",
            title="Lagrangian Neural Networks",
            authors=["Miles Cranmer", "Sam Greydanus", "Stephan Hoyer", "Peter Battaglia", "David Spergel", "Shirley Ho"],
            year=2020,
            venue="ICLR Workshop",
            arxiv_id="2003.04630",
            domain="physics",
            abstract=(
                "Lagrangian Neural Networks parameterize arbitrary Lagrangians using neural networks without requiring "
                "canonical momentum coordinates, learning Euler-Lagrange dynamics directly from generalized coordinates."
            ),
            full_text=(
                "Using the Euler-Lagrange equation $$\\frac{d}{dt}\\frac{\\partial \\mathcal{L}}{\\partial \\dot{q}} - \\frac{\\partial \\mathcal{L}}{\\partial q} = 0$$, "
                "accelerations follow $\\ddot{q} = (\\nabla_{\\dot{q}}\\nabla_{\\dot{q}}^\\top \\mathcal{L})^{-1}(\\nabla_q \\mathcal{L} - (\\nabla_q \\nabla_{\\dot{q}}^\\top \\mathcal{L})\\dot{q})$."
            ),
            concepts=["Lagrangian Mechanics", "Euler-Lagrange", "Generalized Coordinates", "Conservation Laws"],
        ),
        PaperRecord(
            id="arxiv:1606.02295",
            title="Solving the quantum many-body problem with artificial neural networks",
            authors=["Giuseppe Carleo", "Matthias Troyer"],
            year=2017,
            venue="Science",
            arxiv_id="1606.02295",
            doi="10.1126/science.aag2302",
            domain="physics",
            abstract=(
                "We introduce a variational representation of quantum many-body wavefunctions based on artificial neural networks "
                "(Restricted Boltzmann Machines) optimized via variational Monte Carlo."
            ),
            full_text=(
                "The neural-network quantum state $\\Psi_M(s; W)$ approximates ground states of spin Hamiltonians $H$ by minimizing "
                "the variational energy $$E(W) = \\frac{\\langle \\Psi_M | H | \\Psi_M \\rangle}{\\langle \\Psi_M | \\Psi_M \\rangle}$$ "
                "using stochastic reconfiguration."
            ),
            concepts=["Quantum Many-Body", "Variational Monte Carlo", "Wavefunction", "Hamiltonian", "Neural Quantum States"],
        ),
        PaperRecord(
            id="arxiv:1706.03762",
            title="Attention Is All You Need",
            authors=["Ashish Vaswani", "Noam Shazeer", "Niki Parmar", "Jakob Uszkoreit", "Llion Jones", "Aidan N. Gomez", "Lukasz Kaiser", "Illia Polosukhin"],
            year=2017,
            venue="NeurIPS",
            arxiv_id="1706.03762",
            domain="ai_ml",
            abstract=(
                "We propose the Transformer, a network architecture based solely on attention mechanisms, dispensing with "
                "recurrence and convolutions entirely."
            ),
            full_text=(
                "Scaled dot-product attention computes $$\\text{Attention}(Q, K, V) = \\text{softmax}\\left(\\frac{QK^\\top}{\\sqrt{d_k}}\\right)V$$ "
                "across multi-head projections with sinusoidal positional encodings."
            ),
            concepts=["Transformer", "Self-Attention", "Sequence Modeling", "Multi-Head Attention"],
        ),
        PaperRecord(
            id="arxiv:1412.6980",
            title="Adam: A Method for Stochastic Optimization",
            authors=["Diederik P. Kingma", "Jimmy Ba"],
            year=2015,
            venue="ICLR",
            arxiv_id="1412.6980",
            domain="ai_ml",
            abstract=(
                "We introduce Adam, an algorithm for first-order gradient-based optimization of stochastic objective functions "
                "based on adaptive estimates of lower-order moments."
            ),
            full_text=(
                "Exponential moving averages of gradient and squared gradient are bias-corrected: "
                "$$\\hat{m}_t = \\frac{m_t}{1 - \\beta_1^t}, \\quad \\hat{v}_t = \\frac{v_t}{1 - \\beta_2^t}, \\quad \\theta_t = \\theta_{t-1} - \\alpha \\frac{\\hat{m}_t}{\\sqrt{\\hat{v}_t} + \\epsilon}$$."
            ),
            concepts=["Optimization", "Stochastic Gradient Descent", "Adaptive Moments"],
        ),
    ]


async def search_arxiv_live(query: str, max_results: int = 5) -> list[PaperRecord]:
    """Query arXiv Atom API (returns empty list gracefully if offline)."""
    url = "https://export.arxiv.org/api/query"
    try:
        async with httpx.AsyncClient(timeout=8.0) as client:
            r = await client.get(url, params={"search_query": f"all:{query}", "start": 0, "max_results": max_results})
            if r.status_code != 200:
                return []
        root = ET.fromstring(r.text)
        ns = {"atom": "http://www.w3.org/2005/Atom"}
        out: list[PaperRecord] = []
        for entry in root.findall("atom:entry", ns):
            raw_id = (entry.findtext("atom:id", "", ns) or "").split("/abs/")[-1].split("v")[0]
            title = " ".join((entry.findtext("atom:title", "", ns) or "").split())
            summary = " ".join((entry.findtext("atom:summary", "", ns) or "").split())
            pub = (entry.findtext("atom:published", "2024", ns) or "2024")[:4]
            authors = [a.findtext("atom:name", "", ns) or "" for a in entry.findall("atom:author", ns)]
            if raw_id and title:
                out.append(
                    PaperRecord(
                        id=f"arxiv:{raw_id}",
                        title=title,
                        authors=[a for a in authors if a],
                        year=int(pub) if pub.isdigit() else 2024,
                        arxiv_id=raw_id,
                        domain="physics" if any(k in (title + summary).lower() for k in ("quantum", "hamiltonian", "physics", "schrodinger")) else "ai_ml",
                        abstract=summary,
                        full_text=summary,
                        source="arxiv_live",
                    )
                )
        return out
    except Exception:
        return []


async def search_openalex_live(query: str, max_results: int = 5) -> list[PaperRecord]:
    """Query OpenAlex works API (returns empty list gracefully if offline)."""
    try:
        async with httpx.AsyncClient(timeout=8.0) as client:
            r = await client.get("https://api.openalex.org/works", params={"search": query, "per-page": max_results})
            if r.status_code != 200:
                return []
            items = r.json().get("results", [])
        out: list[PaperRecord] = []
        for w in items:
            wid = (w.get("id") or "").split("/")[-1]
            title = w.get("title") or ""
            year = int(w.get("publication_year") or 2024)
            doi = (w.get("doi") or "").replace("https://doi.org/", "") or None
            authors = [a.get("author", {}).get("display_name", "") for a in (w.get("authorships") or [])[:5]]
            concepts = [c.get("display_name", "") for c in (w.get("concepts") or [])[:5] if c.get("display_name")]
            if wid and title:
                out.append(
                    PaperRecord(
                        id=f"openalex:{wid}",
                        title=title,
                        authors=[a for a in authors if a],
                        year=year,
                        venue="OpenAlex",
                        doi=doi,
                        abstract=f"OpenAlex record: {title}",
                        full_text=f"{title}. Concepts: {', '.join(concepts)}",
                        concepts=concepts,
                        source="openalex_live",
                    )
                )
        return out
    except Exception:
        return []
