"""Pydantic schemas for ResearchOS papers, equations, retrieval, citation checks, hypotheses, and approval."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


class PaperRecord(BaseModel):
    id: str
    title: str
    authors: list[str]
    year: int
    venue: str = "arXiv"
    arxiv_id: str | None = None
    doi: str | None = None
    domain: Literal["physics", "ai_ml", "scientific_ml"] = "scientific_ml"
    abstract: str
    full_text: str = ""
    equations: list[str] = Field(default_factory=list)
    physics_operators: list[str] = Field(default_factory=list)
    concepts: list[str] = Field(default_factory=list)
    verified: bool = True
    source: Literal["corpus", "arxiv_live", "openalex_live", "pdf_upload"] = "corpus"


class DiscoveryRequest(BaseModel):
    query: str = Field(..., min_length=2)
    physics_mode: bool = True
    use_live_apis: bool = False
    max_results: int = Field(default=6, ge=1, le=20)


class CompareRequest(BaseModel):
    paper_ids: list[str] = Field(..., min_length=2, max_length=5)


class CitationVerifyRequest(BaseModel):
    draft_text: str = Field(..., min_length=5)


class LiteratureReviewRequest(BaseModel):
    topic: str = Field(..., min_length=3)
    paper_ids: list[str] | None = None
    physics_mode: bool = True


class HypothesisApprovalRequest(BaseModel):
    approved: bool
    reviewer: str = "researcher"
    notes: str = ""
