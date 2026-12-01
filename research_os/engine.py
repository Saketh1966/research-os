"""Citation-aware retrieval, citation verifier, knowledge graph, physics gap explorer, BibTeX & HITL."""

from __future__ import annotations

import re
import uuid
from typing import Any

from rank_bm25 import BM25Okapi

from research_os.corpus import builtin_verified_papers, search_arxiv_live, search_openalex_live
from research_os.models import PaperRecord
from research_os.parser import extract_equations_and_operators, parse_pdf_bytes

_WORD_RE = re.compile(r"[a-z0-9]+")
_ARXIV_CITE_RE = re.compile(r"\barxiv[:\s]*(\d{4}\.\d{4,5})\b", re.IGNORECASE)
_DOI_CITE_RE = re.compile(r"\b(10\.\d{4,9}/[-._;()/:A-Z0-9]+)\b", re.IGNORECASE)
_BRACKET_CITE_RE = re.compile(r"\[([A-Z][A-Za-z-]+(?:\s+et\s+al\.?)?,?\s*\d{4})\]")


class ResearchWorkspace:
    """Orchestrates verified paper storage, retrieval, verification, graphs, hypotheses, and HITL."""

    def __init__(self) -> None:
        self.papers: dict[str, PaperRecord] = {}
        self.reviews_and_hypotheses: dict[str, dict[str, Any]] = {}
        for p in builtin_verified_papers():
            self._enrich_and_store(p)

    def _enrich_and_store(self, paper: PaperRecord) -> PaperRecord:
        combined = f"{paper.title}\n{paper.abstract}\n{paper.full_text}"
        eqs, ops = extract_equations_and_operators(combined)
        paper.equations = sorted(set(paper.equations + eqs))
        paper.physics_operators = sorted(set(paper.physics_operators + ops))
        self.papers[paper.id] = paper
        return paper

    def ingest_pdf(self, filename: str, raw_bytes: bytes, title: str | None = None) -> PaperRecord:
        text = parse_pdf_bytes(raw_bytes)
        if not text.strip():
            raise ValueError("No extractable text found in PDF.")
        pid = f"pdf:{uuid.uuid4().hex[:8]}"
        paper = PaperRecord(
            id=pid,
            title=title or filename,
            authors=["Uploaded Author"],
            year=2026,
            venue="Local PDF",
            abstract=text[:400],
            full_text=text,
            source="pdf_upload",
        )
        return self._enrich_and_store(paper)

    async def discover(self, query: str, physics_mode: bool = True, use_live_apis: bool = False, max_results: int = 6) -> list[dict[str, Any]]:
        if use_live_apis:
            live_arxiv = await search_arxiv_live(query, max_results=3)
            live_oa = await search_openalex_live(query, max_results=3)
            for p in live_arxiv + live_oa:
                if p.id not in self.papers:
                    self._enrich_and_store(p)

        docs = list(self.papers.values())
        tokenized = [
            _WORD_RE.findall(f"{p.title} {p.abstract} {p.full_text} {' '.join(p.concepts)} {' '.join(p.physics_operators)}".lower())
            for p in docs
        ]
        bm25 = BM25Okapi(tokenized)
        q_tokens = _WORD_RE.findall(query.lower())
        scores = bm25.get_scores(q_tokens)

        ranked = []
        for idx, p in enumerate(docs):
            s = float(scores[idx])
            if physics_mode and (p.domain in {"physics", "scientific_ml"} or p.physics_operators):
                s += 0.35
            ranked.append((s, p))
        ranked.sort(key=lambda item: -item[0])

        return [
            {
                "score": round(score, 4),
                "paper": paper.model_dump(),
            }
            for score, paper in ranked[:max_results]
        ]

    def verify_citations(self, draft_text: str) -> dict[str, Any]:
        """Verify arXiv IDs, DOIs, and [Author, Year] claims strictly against the verified library."""
        known_arxiv = {p.arxiv_id: p for p in self.papers.values() if p.arxiv_id}
        known_dois = {p.doi.lower(): p for p in self.papers.values() if p.doi}

        findings: list[dict[str, Any]] = []
        for aid in _ARXIV_CITE_RE.findall(draft_text):
            if aid in known_arxiv:
                p = known_arxiv[aid]
                findings.append({"citation": f"arXiv:{aid}", "status": "VERIFIED", "matched_paper": p.title})
            else:
                findings.append({"citation": f"arXiv:{aid}", "status": "UNVERIFIED", "matched_paper": None})

        for doi in _DOI_CITE_RE.findall(draft_text):
            if doi.lower() in known_dois:
                p = known_dois[doi.lower()]
                findings.append({"citation": f"DOI:{doi}", "status": "VERIFIED", "matched_paper": p.title})
            else:
                findings.append({"citation": f"DOI:{doi}", "status": "UNVERIFIED", "matched_paper": None})

        for br in _BRACKET_CITE_RE.findall(draft_text):
            year_m = re.search(r"\d{4}", br)
            surname = br.split()[0].rstrip(",").lower()
            year = int(year_m.group(0)) if year_m else -1
            match = next(
                (
                    p
                    for p in self.papers.values()
                    if p.year == year and any(surname in a.lower() for a in p.authors)
                ),
                None,
            )
            findings.append(
                {
                    "citation": f"[{br}]",
                    "status": "VERIFIED" if match else "UNVERIFIED",
                    "matched_paper": match.title if match else None,
                }
            )

        verified_cnt = sum(1 for f in findings if f["status"] == "VERIFIED")
        unverified_cnt = sum(1 for f in findings if f["status"] == "UNVERIFIED")
        return {
            "total_citations_checked": len(findings),
            "verified_count": verified_cnt,
            "unverified_count": unverified_cnt,
            "all_verified": len(findings) > 0 and unverified_cnt == 0,
            "details": findings,
        }

    def compare_papers(self, paper_ids: list[str]) -> dict[str, Any]:
        selected = [self.papers[pid] for pid in paper_ids if pid in self.papers]
        if len(selected) < 2:
            raise ValueError("Select at least 2 valid paper IDs to compare.")
        shared_concepts = set(selected[0].concepts)
        for p in selected[1:]:
            shared_concepts &= set(p.concepts)

        return {
            "papers": [
                {
                    "id": p.id,
                    "title": p.title,
                    "year": p.year,
                    "domain": p.domain,
                    "equations_count": len(p.equations),
                    "equations": p.equations[:3],
                    "physics_operators": p.physics_operators,
                    "concepts": p.concepts,
                }
                for p in selected
            ],
            "shared_concepts": sorted(shared_concepts),
        }

    def knowledge_graph(self) -> dict[str, Any]:
        nodes: list[dict[str, Any]] = []
        edges: list[dict[str, str]] = []
        seen_concepts: set[str] = set()
        for p in self.papers.values():
            nodes.append({"id": p.id, "label": p.title[:38], "kind": "paper", "domain": p.domain})
            for c in p.concepts[:5]:
                cid = f"concept:{c}"
                if cid not in seen_concepts:
                    seen_concepts.add(cid)
                    nodes.append({"id": cid, "label": c, "kind": "concept", "domain": p.domain})
                edges.append({"source": p.id, "target": cid})
        return {"nodes": nodes, "edges": edges}

    def generate_review_and_hypotheses(
        self, topic: str, paper_ids: list[str] | None = None, physics_mode: bool = True
    ) -> dict[str, Any]:
        """Generate grounded synthesis + clearly labeled unverified hypotheses queued for human approval."""
        pool = [self.papers[pid] for pid in paper_ids if pid in self.papers] if paper_ids else list(self.papers.values())
        if physics_mode:
            pool = sorted(pool, key=lambda p: (0 if p.domain in {"physics", "scientific_ml"} else 1, -len(p.equations)))
        selected = pool[:4]

        review_lines = [f"## Grounded Literature Synthesis: {topic}", ""]
        for p in selected:
            cite_tag = f"[{p.authors[0].split()[-1]}, {p.year}]" if p.authors else f"[{p.id}]"
            eq_note = f" Key formulation: `{p.equations[0]}`." if p.equations else ""
            review_lines.append(f"- **{p.title}** {cite_tag} (`{p.id}`): {p.abstract[:220]}{eq_note}")

        all_concepts = [c for p in selected for c in p.concepts]
        unique_ops = sorted({op for p in selected for op in p.physics_operators})
        hypotheses = [
            {
                "id": f"hyp-{uuid.uuid4().hex[:8]}",
                "status": "generated_hypothesis_unverified",
                "is_established_finding": False,
                "statement": (
                    f"Tentative Hypothesis: Combining {unique_ops[0] if unique_ops else 'variational'} constraints "
                    f"with {all_concepts[0] if all_concepts else topic} could reduce conservation-law drift in long-horizon rollouts."
                ),
                "research_gap": "Few benchmarks systematically measure long-horizon symplectic energy drift under noisy irregular observations.",
                "requires_experimental_validation": True,
            }
        ]

        artifact_id = f"rev-{uuid.uuid4().hex[:8]}"
        record = {
            "artifact_id": artifact_id,
            "topic": topic,
            "physics_mode": physics_mode,
            "approval_status": "pending_human_approval",
            "reviewer": None,
            "cited_paper_ids": [p.id for p in selected],
            "review_markdown": "\n".join(review_lines),
            "hypotheses": hypotheses,
            "disclaimer": "Generated hypotheses are exploratory prompts for human review—NOT established scientific findings.",
        }
        self.reviews_and_hypotheses[artifact_id] = record
        return record

    def approve_artifact(self, artifact_id: str, approved: bool, reviewer: str, notes: str) -> dict[str, Any]:
        if artifact_id not in self.reviews_and_hypotheses:
            raise KeyError(f"Review artifact '{artifact_id}' not found")
        rec = self.reviews_and_hypotheses[artifact_id]
        rec["approval_status"] = "approved" if approved else "rejected"
        rec["reviewer"] = reviewer
        rec["review_notes"] = notes
        return rec

    def export_bibtex(self, paper_ids: list[str] | None = None) -> str:
        targets = [self.papers[pid] for pid in paper_ids if pid in self.papers] if paper_ids else list(self.papers.values())
        entries: list[str] = []
        for p in targets:
            first_last = p.authors[0].split()[-1].lower() if p.authors else "unknown"
            key = re.sub(r"[^a-z0-9]", "", f"{first_last}{p.year}")
            authors_str = " and ".join(p.authors)
            extra = f"  eprint = {{{p.arxiv_id}}},\n  archivePrefix = {{arXiv}},\n" if p.arxiv_id else ""
            doi_str = f"  doi = {{{p.doi}}},\n" if p.doi else ""
            entries.append(
                f"@article{{{key},\n"
                f"  title = {{{p.title}}},\n"
                f"  author = {{{authors_str}}},\n"
                f"  year = {{{p.year}}},\n"
                f"  journal = {{{p.venue}}},\n"
                f"{extra}{doi_str}}}"
            )
        return "\n\n".join(entries)
