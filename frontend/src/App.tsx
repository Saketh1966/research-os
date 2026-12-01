import { useCallback, useEffect, useState } from 'react';
import { Atom, BookOpen, CheckCircle2, FileCheck2, Network, Search } from 'lucide-react';

interface Paper {
  id: string;
  title: string;
  authors: string[];
  year: number;
  domain: string;
  abstract: string;
  equations: string[];
  physics_operators: string[];
  concepts: string[];
}

export default function App() {
  const [tab, setTab] = useState<'discover' | 'verify' | 'graph' | 'review'>('discover');
  const [query, setQuery] = useState('Hamiltonian symplectic conservation quantum');
  const [physicsMode, setPhysicsMode] = useState(true);
  const [results, setResults] = useState<{ score: number; paper: Paper }[]>([]);
  const [draft, setDraft] = useState('PINNs (arXiv:1711.10561) and [Greydanus, 2019] preserve structure, unlike fake arXiv:9999.99999.');
  const [verifyRes, setVerifyRes] = useState<{ verified_count: number; unverified_count: number; details: { citation: string; status: string; matched_paper: string | null }[] } | null>(null);
  const [graph, setGraph] = useState<{ nodes: { id: string; label: string; kind: string }[]; edges: { source: string; target: string }[] } | null>(null);
  const [review, setReview] = useState<{ artifact_id: string; approval_status: string; review_markdown: string; hypotheses: { statement: string; research_gap: string }[] } | null>(null);
  const [bibtex, setBibtex] = useState('');

  const runDiscover = useCallback(async () => {
    const [d, g, b] = await Promise.all([
      fetch('/api/v1/discover', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query, physics_mode: physicsMode, max_results: 6 }),
      }).then((r) => r.json()),
      fetch('/api/v1/knowledge-graph').then((r) => r.json()),
      fetch('/api/v1/bibtex').then((r) => r.json()),
    ]);
    setResults(d.results);
    setGraph(g);
    setBibtex(b.bibtex);
  }, [physicsMode, query]);

  useEffect(() => {
    void runDiscover();
  }, [runDiscover]);

  return (
    <div className="shell">
      <header className="topbar">
        <div className="brand">
          <div className="brand-mark"><Atom size={19} /></div>
          <div>
            <h1>ResearchOS</h1>
            <p>arXiv &amp; OpenAlex Discovery · Equation Extraction · Citation Verification · Physics Mode</p>
          </div>
        </div>
        <label className="row" style={{ fontSize: 13 }}>
          <input type="checkbox" checked={physicsMode} onChange={(e) => setPhysicsMode(e.target.checked)} />
          Physics Research Mode
        </label>
      </header>

      <nav className="tabs">
        <button className={`tab-btn ${tab === 'discover' ? 'active' : ''}`} onClick={() => setTab('discover')}><Search size={14} /> Literature &amp; Equations</button>
        <button className={`tab-btn ${tab === 'verify' ? 'active' : ''}`} onClick={() => setTab('verify')}><FileCheck2 size={14} /> Citation Verifier &amp; BibTeX</button>
        <button className={`tab-btn ${tab === 'graph' ? 'active' : ''}`} onClick={() => setTab('graph')}><Network size={14} /> Knowledge Graph</button>
        <button className={`tab-btn ${tab === 'review' ? 'active' : ''}`} onClick={() => setTab('review')}><BookOpen size={14} /> Synthesis &amp; HITL Approval</button>
      </nav>

      {tab === 'discover' && (
        <div className="card">
          <div className="row" style={{ marginBottom: 14 }}>
            <input style={{ flex: 1 }} value={query} onChange={(e) => setQuery(e.target.value)} />
            <button className="btn primary" onClick={() => void runDiscover()}>Search Corpus</button>
          </div>
          {results.map(({ score, paper }) => (
            <div key={paper.id} style={{ padding: '12px 0', borderBottom: '1px solid var(--border)' }}>
              <div className="row" style={{ justifyContent: 'space-between' }}>
                <strong>{paper.title}</strong>
                <span className="badge info mono">{paper.id} · score {score}</span>
              </div>
              <div style={{ fontSize: 12, color: 'var(--muted)', margin: '4px 0' }}>
                {paper.authors.slice(0, 3).join(', ')} ({paper.year}) ·{' '}
                {paper.physics_operators.map((op) => <span key={op} className="badge ok" style={{ marginRight: 4 }}>{op}</span>)}
              </div>
              <div style={{ fontSize: 13 }}>{paper.abstract}</div>
              {paper.equations.length > 0 && (
                <pre className="box mono">Equation: {paper.equations[0]}</pre>
              )}
            </div>
          ))}
        </div>
      )}

      {tab === 'verify' && (
        <div className="grid-2">
          <div className="card">
            <strong>Verify Draft Citations (No Fabricated References)</strong>
            <textarea style={{ width: '100%', minHeight: 110, marginTop: 8 }} value={draft} onChange={(e) => setDraft(e.target.value)} />
            <button
              className="btn primary"
              style={{ marginTop: 10 }}
              onClick={() =>
                void fetch('/api/v1/verify-citations', {
                  method: 'POST',
                  headers: { 'Content-Type': 'application/json' },
                  body: JSON.stringify({ draft_text: draft }),
                })
                  .then((r) => r.json())
                  .then(setVerifyRes)
              }
            >
              Verify Citations
            </button>
            {verifyRes && (
              <div style={{ marginTop: 12 }}>
                {verifyRes.details.map((d, i) => (
                  <div key={i} className="row" style={{ marginBottom: 6 }}>
                    <span className={`badge ${d.status === 'VERIFIED' ? 'ok' : 'err'}`}>{d.status}</span>
                    <span className="mono">{d.citation}</span>
                    <span style={{ fontSize: 12, color: 'var(--muted)' }}>{d.matched_paper ?? 'Not found in verified store'}</span>
                  </div>
                ))}
              </div>
            )}
          </div>
          <div className="card">
            <strong>Verified BibTeX Export</strong>
            <pre className="box mono" style={{ maxHeight: 320, overflow: 'auto' }}>{bibtex}</pre>
          </div>
        </div>
      )}

      {tab === 'graph' && graph && (
        <div className="card">
          <strong>Research Knowledge Graph ({graph.nodes.length} nodes · {graph.edges.length} edges)</strong>
          <div className="row" style={{ marginTop: 12 }}>
            {graph.nodes.map((n) => (
              <span key={n.id} className={`badge ${n.kind === 'paper' ? 'info' : 'ok'}`}>{n.label}</span>
            ))}
          </div>
        </div>
      )}

      {tab === 'review' && (
        <div className="card">
          <div className="row" style={{ justifyContent: 'space-between', marginBottom: 12 }}>
            <strong>Literature Synthesis &amp; Exploratory Hypothesis Queue</strong>
            <button
              className="btn primary"
              onClick={() =>
                void fetch('/api/v1/reviews', {
                  method: 'POST',
                  headers: { 'Content-Type': 'application/json' },
                  body: JSON.stringify({ topic: query, physics_mode: physicsMode }),
                })
                  .then((r) => r.json())
                  .then(setReview)
              }
            >
              Generate Grounded Review
            </button>
          </div>
          {review && (
            <>
              <div className="row" style={{ marginBottom: 10 }}>
                <span className={`badge ${review.approval_status === 'approved' ? 'ok' : 'warn'}`}>{review.approval_status}</span>
                {review.approval_status === 'pending_human_approval' && (
                  <button
                    className="btn"
                    onClick={() =>
                      void fetch(`/api/v1/reviews/${review.artifact_id}/approve`, {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ approved: true, reviewer: 'researcher', notes: 'Verified' }),
                      })
                        .then((r) => r.json())
                        .then(setReview)
                    }
                  >
                    <CheckCircle2 size={14} /> Human Approve
                  </button>
                )}
              </div>
              <pre className="box">{review.review_markdown}</pre>
              <pre className="box">{review.hypotheses[0]?.statement}{'\n'}Gap: {review.hypotheses[0]?.research_gap}</pre>
            </>
          )}
        </div>
      )}
    </div>
  );
}
