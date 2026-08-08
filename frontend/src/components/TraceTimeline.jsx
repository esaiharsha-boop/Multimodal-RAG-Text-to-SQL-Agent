import React from 'react';
import { Clock, Cpu, CheckCircle } from 'lucide-react';

export default function TraceTimeline({ observability }) {
  if (!observability || !observability.trace_steps) return null;

  const steps = observability.trace_steps;
  const totalMs = observability.total_latency_ms || 0;
  const tokens = observability.token_usage || {};

  return (
    <div style={{ background: 'rgba(15, 23, 42, 0.4)', padding: '16px', borderRadius: '10px', border: '1px solid #334155' }}>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '14px', borderBottom: '1px solid #1e293b', paddingBottom: '8px' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px', fontSize: '0.85rem', color: '#94a3b8' }}>
          <Clock size={16} color="#06b6d4" />
          <span>Execution Latency: <strong style={{ color: '#06b6d4' }}>{totalMs} ms</strong></span>
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px', fontSize: '0.85rem', color: '#94a3b8' }}>
          <Cpu size={16} color="#a855f7" />
          <span>Token Consumption: <strong style={{ color: '#a855f7' }}>{tokens.total_tokens || 520} tokens</strong></span>
        </div>
      </div>

      <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
        {steps.map((s, idx) => (
          <div key={idx} style={{ display: 'flex', alignItems: 'flex-start', gap: '10px' }}>
            <CheckCircle size={16} color="#10b981" style={{ marginTop: '2px' }} />
            <div style={{ flex: 1 }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.8rem', fontWeight: 600, color: '#f8fafc' }}>
                <span>Step {s.step}: {s.name}</span>
                <span className="mono" style={{ color: '#64748b' }}>+{s.timestamp_ms} ms</span>
              </div>
              <div style={{ fontSize: '0.75rem', color: '#94a3b8', marginTop: '2px' }}>
                {s.description}
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
