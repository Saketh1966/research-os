"""FastAPI application for ResearchOS."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from research_os import __version__
from research_os.engine import ResearchWorkspace
from research_os.models import (
    CitationVerifyRequest,
    CompareRequest,
    DiscoveryRequest,
    HypothesisApprovalRequest,
    LiteratureReviewRequest,
)


def create_app() -> FastAPI:
    ws = ResearchWorkspace()
    app = FastAPI(title="ResearchOS", version=__version__)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=False,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/api/v1/health")
    async def health() -> dict[str, Any]:
        return {"status": "ok", "version": __version__, "papers": len(ws.papers)}

    @app.get("/api/v1/papers")
    async def list_papers() -> dict[str, Any]:
        return {"papers": [p.model_dump() for p in ws.papers.values()]}

    @app.post("/api/v1/discover")
    async def discover(body: DiscoveryRequest) -> dict[str, Any]:
        return {"results": await ws.discover(body.query, body.physics_mode, body.use_live_apis, body.max_results)}

    @app.post("/api/v1/ingest-pdf")
    async def ingest_pdf(file: UploadFile = File(...)) -> dict[str, Any]:
        raw = await file.read()
        try:
            paper = ws.ingest_pdf(file.filename or "upload.pdf", raw)
            return {"paper": paper.model_dump()}
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @app.post("/api/v1/compare")
    async def compare(body: CompareRequest) -> dict[str, Any]:
        try:
            return ws.compare_papers(body.paper_ids)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @app.post("/api/v1/verify-citations")
    async def verify_citations(body: CitationVerifyRequest) -> dict[str, Any]:
        return ws.verify_citations(body.draft_text)

    @app.get("/api/v1/knowledge-graph")
    async def graph() -> dict[str, Any]:
        return ws.knowledge_graph()

    @app.post("/api/v1/reviews")
    async def create_review(body: LiteratureReviewRequest) -> dict[str, Any]:
        return ws.generate_review_and_hypotheses(body.topic, body.paper_ids, body.physics_mode)

    @app.get("/api/v1/reviews")
    async def list_reviews() -> dict[str, Any]:
        return {"reviews": list(ws.reviews_and_hypotheses.values())}

    @app.post("/api/v1/reviews/{artifact_id}/approve")
    async def approve_review(artifact_id: str, body: HypothesisApprovalRequest) -> dict[str, Any]:
        try:
            return ws.approve_artifact(artifact_id, body.approved, body.reviewer, body.notes)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

    @app.get("/api/v1/bibtex")
    async def bibtex() -> dict[str, str]:
        return {"bibtex": ws.export_bibtex()}

    dist_dir = Path(__file__).resolve().parent.parent / "frontend" / "dist"
    if dist_dir.exists() and (dist_dir / "index.html").exists():
        assets_dir = dist_dir / "assets"
        if assets_dir.exists():
            app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="frontend-assets")

        @app.get("/{full_path:path}")
        async def serve_spa(full_path: str):
            if full_path.startswith("api/"):
                raise HTTPException(status_code=404, detail="Not found")
            candidate = dist_dir / full_path
            if full_path and candidate.exists() and candidate.is_file():
                return FileResponse(str(candidate))
            return FileResponse(str(dist_dir / "index.html"))

    return app


app = create_app()
