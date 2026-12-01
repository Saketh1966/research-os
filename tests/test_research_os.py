"""Tests for ResearchOS citation verification, equation extraction, physics mode, BibTeX, and approval."""

from fastapi.testclient import TestClient

from research_os.main import create_app


def test_discovery_equation_extraction_and_citation_verification() -> None:
    with TestClient(create_app()) as client:
        assert client.get("/api/v1/health").status_code == 200

        disc = client.post(
            "/api/v1/discover",
            json={"query": "Hamiltonian energy conservation symplectic", "physics_mode": True},
        )
        assert disc.status_code == 200
        top = disc.json()["results"][0]["paper"]
        assert "Hamiltonian" in top["title"]
        assert len(top["equations"]) >= 1
        assert "Hamiltonian" in top["physics_operators"]

        # Citation verification catches fabricated arXiv IDs & fake [Author, Year] while verifying real ones
        ver = client.post(
            "/api/v1/verify-citations",
            json={
                "draft_text": "PINNs (arXiv:1711.10561) and [Greydanus, 2019] conserve structure, unlike fake paper arXiv:9999.99999 or [Doe, 2099]."
            },
        )
        assert ver.status_code == 200
        vb = ver.json()
        assert vb["verified_count"] == 2
        assert vb["unverified_count"] == 2
        assert vb["all_verified"] is False


def test_comparison_review_human_approval_and_bibtex() -> None:
    with TestClient(create_app()) as client:
        cmp_res = client.post(
            "/api/v1/compare",
            json={"paper_ids": ["arxiv:1906.01563", "arxiv:2003.04630"]},
        )
        assert cmp_res.status_code == 200
        assert "Conservation Laws" in cmp_res.json()["shared_concepts"]

        rev = client.post(
            "/api/v1/reviews",
            json={"topic": "Symplectic Physics-Informed ML", "physics_mode": True},
        )
        assert rev.status_code == 200
        rb = rev.json()
        assert rb["approval_status"] == "pending_human_approval"
        assert rb["hypotheses"][0]["is_established_finding"] is False

        app_res = client.post(
            f"/api/v1/reviews/{rb['artifact_id']}/approve",
            json={"approved": True, "reviewer": "saketh", "notes": "Reviewed"},
        )
        assert app_res.status_code == 200
        assert app_res.json()["approval_status"] == "approved"

        bib = client.get("/api/v1/bibtex")
        assert bib.status_code == 200
        assert "@article{" in bib.json()["bibtex"]
