"""PDF ingestion (pypdf), LaTeX equation extraction, and physics-operator tagging."""

from __future__ import annotations

import io
import re

from pypdf import PdfReader

_DISPLAY_EQ_RE = re.compile(r"\$\$(.+?)\$\$|\\begin\{equation\*?\}(.+?)\\end\{equation\*?\}", re.DOTALL)
_INLINE_EQ_RE = re.compile(r"(?<!\$)\$([^$\n]{3,120})\$(?!\$)")

_PHYSICS_OPERATORS = {
    "Hamiltonian": re.compile(r"(?:hamiltonian|\\hat\{H\}|H_\\theta|dq/dt|dp/dt)", re.IGNORECASE),
    "Lagrangian": re.compile(r"(?:lagrangian|euler-lagrange|\\mathcal\{L\}|\\partial \\dot\{q\})", re.IGNORECASE),
    "Schrodinger / Quantum": re.compile(r"(?:schr[oö]dinger|\\psi|wavefunction|many-body|variational)", re.IGNORECASE),
    "Differential / PDE": re.compile(r"(?:\\partial|\\nabla|navier-stokes|pde|differential)", re.IGNORECASE),
    "Conservation / Symplectic": re.compile(r"(?:conservation|symplectic|liouville|invariant)", re.IGNORECASE),
}


def extract_equations_and_operators(text: str) -> tuple[list[str], list[str]]:
    """Extract LaTeX display/inline equations and tag physics operators."""
    eqs: list[str] = []
    for m in _DISPLAY_EQ_RE.finditer(text):
        eq = (m.group(1) or m.group(2) or "").strip()
        if eq and eq not in eqs:
            eqs.append(eq)
    for m in _INLINE_EQ_RE.finditer(text):
        eq = m.group(1).strip()
        if eq and eq not in eqs:
            eqs.append(eq)

    ops = [name for name, pat in _PHYSICS_OPERATORS.items() if pat.search(text)]
    return eqs[:20], ops


def parse_pdf_bytes(raw_bytes: bytes) -> str:
    """Safely extract text from uploaded PDF bytes using pypdf."""
    reader = PdfReader(io.BytesIO(raw_bytes))
    pages = []
    for idx, page in enumerate(reader.pages[:60]):
        txt = page.extract_text() or ""
        if txt.strip():
            pages.append(f"[Page {idx + 1}]\n{txt.strip()}")
    return "\n\n".join(pages)
