import React, { useState, useEffect } from 'react';
import { Bot, Search, Database, FileText, Image as ImageIcon, Layers, Activity, Sparkles, Award } from 'lucide-react';
import CitationDrawer from './components/CitationDrawer';
import TraceTimeline from './components/TraceTimeline';
import SchemaViewer from './components/SchemaViewer';

const API_BASE = "http://localhost:8001/api/v1";

const PRESET_QUERIES = [
  { text: "What is the total revenue by region?", mode: "SQL_ANALYTICS" },
  { text: "What is the corporate policy on churn risk scores exceeding 0.35?", mode: "DOCUMENT_RAG" },
  { text: "What does the Q3 revenue chart show for Cloud Infrastructure?", mode: "VISION_ANALYSIS" },
  { text: "Compare Q3 net revenue in the report text with the database revenue.", mode: "HYBRID_FUSION" }
];

export default function App() {
  const [activeTab, setActiveTab] = useState('agent');
  const [question, setQuestion] = useState("What is the total revenue by region?");
  const [mode, setMode] = useState("AUTO");
  const [queryResult, setQueryResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const [dbSchema, setDbSchema] = useState(null);
  const [documents, setDocuments] = useState(null);
  const [evalResult, setEvalResult] = useState(null);
  const [evalLoading, setEvalLoading] = useState(false);

  useEffect(() => {
    fetchMetadata();
  }, []);

  const fetchMetadata = async () => {
    try {
      const sRes = await fetch(`${API_BASE}/schema`);
      const sData = await sRes.json();
      setDbSchema(sData.schema);

      const dRes = await fetch(`${API_BASE}/documents`);
      const dData = await dRes.json();
      setDocuments(dData);
    } catch (err) {
      console.error("API error:", err);
    }
  };

  const handleQuerySubmit = async (e) => {
    if (e) e.preventDefault();
    if (!question.trim()) return;

    setLoading(true);
    setQueryResult(null);
    try {
      const res = await fetch(`${API_BASE}/query`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question, mode })
      });
      const data = await res.json();
      setQueryResult(data);
    } catch (err) {
      console.error("Query processing failed:", err);
    } finally {
      setLoading(false);
    }
  };

  const handleRunEvaluation = async () => {
    setEvalLoading(true);
    try {
      const res = await fetch(`${API_BASE}/eval`);
      const data = await res.json();
      setEvalResult(data);
    } catch (err) {
      console.error("Evaluation error:", err);
    } finally {
      setEvalLoading(false);
    }
  };

  const getIntentBadge = (intent) => {
    if (intent === 'SQL_ANALYTICS') return 'badge badge-sql';
    if (intent === 'DOCUMENT_RAG') return 'badge badge-doc';
    if (intent === 'VISION_ANALYSIS') return 'badge badge-vision';
    return 'badge badge-hybrid';
  };

  return (
    <div style={{ padding: '24px', maxWidth: '1400px', margin: '0 auto' }}>
      
      {/* Header */}
      <header style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '24px' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
          <div style={{ background: 'linear-gradient(135deg, #06b6d4, #a855f7)', padding: '10px', borderRadius: '10px' }}>
            <Bot size={26} color="#ffffff" />
          </div>
          <div>
            <h1 style={{ fontSize: '1.4rem', fontWeight: 700, letterSpacing: '-0.02em' }}>
              MULTIMODAL RAG + TEXT-TO-SQL AGENT
            </h1>
            <p style={{ fontSize: '0.8rem', color: '#94a3b8' }}>
              Documents • Tables • Relational Databases • Charts • Hybrid Fusion Engine
            </p>
          </div>
        </div>

        <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
          <button 
            onClick={() => setActiveTab('agent')}
            style={{ background: activeTab === 'agent' ? '#3b82f6' : 'transparent', color: '#fff', border: '1px solid #334155', padding: '8px 14px', borderRadius: '6px', cursor: 'pointer', fontWeight: 600, display: 'flex', alignItems: 'center', gap: '6px' }}
          >
            <Sparkles size={16} /> Agent Studio
          </button>
          <button 
            onClick={() => setActiveTab('eval')}
            style={{ background: activeTab === 'eval' ? '#3b82f6' : 'transparent', color: '#fff', border: '1px solid #334155', padding: '8px 14px', borderRadius: '6px', cursor: 'pointer', fontWeight: 600, display: 'flex', alignItems: 'center', gap: '6px' }}
          >
            <Award size={16} /> Evaluation Benchmark
          </button>
        </div>
      </header>

      {activeTab === 'agent' && (
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 340px', gap: '20px' }}>
          
          {/* Left Column: Query Bar & Answer Section */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
            
            {/* Search Input Box */}
            <div className="glass-panel" style={{ padding: '20px' }}>
              <form onSubmit={handleQuerySubmit} style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>
                
                {/* Router Mode Selector */}
                <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap', alignItems: 'center' }}>
                  <span style={{ fontSize: '0.8rem', color: '#94a3b8', fontWeight: 600 }}>Router Mode:</span>
                  {['AUTO', 'SQL_ANALYTICS', 'DOCUMENT_RAG', 'VISION_ANALYSIS', 'HYBRID_FUSION'].map(m => (
                    <button
                      key={m}
                      type="button"
                      onClick={() => setMode(m)}
                      style={{
                        background: mode === m ? 'rgba(59, 130, 246, 0.3)' : '#0f172a',
                        color: mode === m ? '#60a5fa' : '#94a3b8',
                        border: mode === m ? '1px solid #3b82f6' : '1px solid #334155',
                        padding: '4px 10px',
                        borderRadius: '6px',
                        fontSize: '0.75rem',
                        fontWeight: 600,
                        cursor: 'pointer'
                      }}
                    >
                      {m}
                    </button>
                  ))}
                </div>

                {/* Input Input Field */}
                <div style={{ display: 'flex', gap: '10px' }}>
                  <input
                    type="text"
                    value={question}
                    onChange={e => setQuestion(e.target.value)}
                    placeholder="Ask any question over documents, SQL database, or charts..."
                    style={{
                      flex: 1,
                      padding: '12px',
                      background: '#090d16',
                      border: '1px solid #334155',
                      borderRadius: '8px',
                      color: '#fff',
                      fontSize: '0.9rem'
                    }}
                  />
                  <button
                    type="submit"
                    disabled={loading}
                    style={{
                      background: 'linear-gradient(135deg, #06b6d4, #a855f7)',
                      color: '#fff',
                      border: 'none',
                      padding: '0 24px',
                      borderRadius: '8px',
                      fontWeight: 600,
                      cursor: 'pointer',
                      display: 'flex',
                      alignItems: 'center',
                      gap: '8px'
                    }}
                  >
                    {loading ? 'Reasoning...' : 'Ask Agent'}
                  </button>
                </div>

                {/* Preset Enterprise Query Suggestions */}
                <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap', alignItems: 'center', marginTop: '4px' }}>
                  <span style={{ fontSize: '0.75rem', color: '#64748b' }}>Try Preset:</span>
                  {PRESET_QUERIES.map((pq, idx) => (
                    <button
                      key={idx}
                      type="button"
                      onClick={() => { setQuestion(pq.text); setMode(pq.mode); }}
                      style={{
                        background: '#0f172a',
                        color: '#cbd5e1',
                        border: '1px solid #1e293b',
                        padding: '4px 8px',
                        borderRadius: '4px',
                        fontSize: '0.75rem',
                        cursor: 'pointer'
                      }}
                    >
                      {pq.text}
                    </button>
                  ))}
                </div>

              </form>
            </div>

            {/* Answer Display */}
            {queryResult && (
              <div className="glass-panel" style={{ padding: '24px' }}>
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '16px', borderBottom: '1px solid #334155', paddingBottom: '12px' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                    <span style={{ fontSize: '0.85rem', color: '#94a3b8' }}>Detected Intent Route:</span>
                    <span className={getIntentBadge(queryResult.intent)}>
                      {queryResult.intent}
                    </span>
                  </div>
                  <span className="mono" style={{ fontSize: '0.8rem', color: '#06b6d4' }}>
                    Latency: {queryResult.observability?.total_latency_ms} ms
                  </span>
                </div>

                <div style={{ lineHeight: '1.6', fontSize: '0.95rem', color: '#f8fafc', whiteSpace: 'pre-wrap', marginBottom: '24px' }}>
                  {queryResult.answer}
                </div>

                {/* Trace Timeline */}
                <TraceTimeline observability={queryResult.observability} />
              </div>
            )}

          </div>

          {/* Right Column: Verified Citations Drawer & Database Schema */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
            <div className="glass-panel" style={{ padding: '20px' }}>
              <CitationDrawer citations={queryResult?.citations || []} />
            </div>

            <div className="glass-panel" style={{ padding: '20px' }}>
              <SchemaViewer schema={dbSchema} />
            </div>
          </div>

        </div>
      )}

      {activeTab === 'eval' && (
        <div className="glass-panel" style={{ padding: '24px', maxWidth: '900px', margin: '0 auto' }}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '20px' }}>
            <h2 style={{ fontSize: '1.2rem', fontWeight: 600 }}>Multimodal RAG & Text-to-SQL Benchmark Studio</h2>
            <button
              onClick={handleRunEvaluation}
              disabled={evalLoading}
              style={{
                background: 'linear-gradient(135deg, #06b6d4, #a855f7)',
                color: '#fff',
                border: 'none',
                padding: '8px 18px',
                borderRadius: '8px',
                fontWeight: 600,
                cursor: 'pointer'
              }}
            >
              {evalLoading ? 'Running Benchmark Test Suite...' : 'Run Benchmark Evaluation'}
            </button>
          </div>

          {evalResult ? (
            <div>
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))', gap: '16px', marginBottom: '24px' }}>
                <div style={{ background: '#0f172a', padding: '14px', borderRadius: '8px', border: '1px solid #334155' }}>
                  <div style={{ fontSize: '0.8rem', color: '#94a3b8' }}>Intent Routing Accuracy</div>
                  <div style={{ fontSize: '1.6rem', fontWeight: 700, color: '#3b82f6', marginTop: '6px' }}>
                    {(evalResult.summary.intent_routing_accuracy * 100).toFixed(1)}%
                  </div>
                </div>

                <div style={{ background: '#0f172a', padding: '14px', borderRadius: '8px', border: '1px solid #334155' }}>
                  <div style={{ fontSize: '0.8rem', color: '#94a3b8' }}>Citation Precision</div>
                  <div style={{ fontSize: '1.6rem', fontWeight: 700, color: '#a855f7', marginTop: '6px' }}>
                    {(evalResult.summary.citation_precision * 100).toFixed(1)}%
                  </div>
                </div>

                <div style={{ background: '#0f172a', padding: '14px', borderRadius: '8px', border: '1px solid #334155' }}>
                  <div style={{ fontSize: '0.8rem', color: '#94a3b8' }}>Hallucination Rate</div>
                  <div style={{ fontSize: '1.6rem', fontWeight: 700, color: '#10b981', marginTop: '6px' }}>
                    {(evalResult.summary.hallucination_rate * 100).toFixed(1)}%
                  </div>
                </div>

                <div style={{ background: '#0f172a', padding: '14px', borderRadius: '8px', border: '1px solid #334155' }}>
                  <div style={{ fontSize: '0.8rem', color: '#94a3b8' }}>Avg Query Latency</div>
                  <div style={{ fontSize: '1.6rem', fontWeight: 700, color: '#06b6d4', marginTop: '6px' }}>
                    {evalResult.summary.avg_latency_ms} ms
                  </div>
                </div>
              </div>
            </div>
          ) : (
            <div style={{ padding: '40px', textAlign: 'center', color: '#94a3b8' }}>
              Click 'Run Benchmark Evaluation' to test retrieval recall, SQL execution, and citation precision.
            </div>
          )}
        </div>
      )}

    </div>
  );
}
