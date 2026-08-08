import React from 'react';
import { Database, Table } from 'lucide-react';

export default function SchemaViewer({ schema }) {
  if (!schema) return <div style={{ color: '#64748b', fontSize: '0.85rem' }}>No database schema available.</div>;

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: '8px', color: '#3b82f6', fontWeight: 600, fontSize: '0.9rem' }}>
        <Database size={18} />
        <span>Discovered Relational DB Schema</span>
      </div>

      {Object.entries(schema).map(([tableName, columns]) => (
        <div key={tableName} style={{ background: 'rgba(15, 23, 42, 0.5)', border: '1px solid #334155', borderRadius: '8px', padding: '10px' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '6px', fontSize: '0.85rem', fontWeight: 600, color: '#f8fafc', marginBottom: '6px' }}>
            <Table size={14} color="#93c5fd" />
            <span>{tableName}</span>
          </div>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px' }}>
            {columns.map(col => (
              <span key={col} className="mono" style={{ background: '#090d16', color: '#94a3b8', padding: '2px 6px', borderRadius: '4px', fontSize: '0.75rem', border: '1px solid #1e293b' }}>
                {col}
              </span>
            ))}
          </div>
        </div>
      ))}
    </div>
  );
}
