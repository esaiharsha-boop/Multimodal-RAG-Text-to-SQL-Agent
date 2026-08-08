import React from 'react';
import { FileText, Database, Image as ImageIcon, ExternalLink } from 'lucide-react';

export default function CitationDrawer({ citations }) {
  if (!citations || citations.length === 0) {
    return <div style={{ color: '#64748b', fontSize: '0.85rem' }}>No verified citations generated for this answer.</div>;
  }

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
      <h3 style={{ fontSize: '0.9rem', color: '#94a3b8', textTransform: 'uppercase', letterSpacing: '0.05em' }}>
        Verified Evidence Citations ({citations.length})
      </h3>

      {citations.map((cit, idx) => {
        const isDoc = cit.type === 'Document';
        const isSql = cit.type === 'SQL Database';
        const isVision = cit.type === 'Chart Image';

        return (
          <div 
            key={idx} 
            style={{ 
              background: 'rgba(15, 23, 42, 0.6)', 
              border: '1px solid #334155', 
              borderRadius: '8px', 
              padding: '12px' 
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '6px' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                {isDoc && <FileText size={16} color="#a855f7" />}
                {isSql && <Database size={16} color="#3b82f6" />}
                {isVision && <ImageIcon size={16} color="#06b6d4" />}
                <span style={{ fontWeight: 600, fontSize: '0.85rem', color: '#f8fafc' }}>
                  {cit.source}
                </span>
              </div>
              <span className={isDoc ? 'badge badge-doc' : isSql ? 'badge badge-sql' : 'badge badge-vision'}>
                {cit.type} {cit.page_number ? `• Page ${cit.page_number}` : ''}
              </span>
            </div>

            {isDoc && cit.snippet && (
              <p style={{ fontSize: '0.8rem', color: '#cbd5e1', lineHeight: '1.4', background: '#090d16', padding: '8px', borderRadius: '4px' }}>
                "{cit.snippet}"
              </p>
            )}

            {isSql && cit.sql_query && (
              <pre className="mono" style={{ fontSize: '0.75rem', color: '#93c5fd', background: '#090d16', padding: '8px', borderRadius: '4px', overflowX: 'auto' }}>
                {cit.sql_query}
              </pre>
            )}

            {isVision && cit.detected_type && (
              <div style={{ fontSize: '0.8rem', color: '#67e8f9' }}>
                Extracted visual metadata: {cit.detected_type}
              </div>
            )}
          </div>
        );
      })}
    </div>
  );
}
