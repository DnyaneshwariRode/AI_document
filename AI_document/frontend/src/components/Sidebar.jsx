import { useState } from "react";
import Icon from "./Icon";

export default function Sidebar({ docs, activeId, history, collapsed, onToggle, onSelect, onNew, onPickHistory }) {
  const [query, setQuery] = useState("");
  const shown = history.filter((h) => h.q.toLowerCase().includes(query.toLowerCase()));

  return (
    <aside className={`sidebar ${collapsed ? "is-collapsed" : ""}`}>
      <div className="brand">
        <span className="brand-mark" />
        {!collapsed && <span className="brand-name">[Your App]</span>}
        <button className="icon-btn on-dark" onClick={onToggle} aria-label={collapsed ? "Expand sidebar" : "Collapse sidebar"}>
          <Icon name="collapse" />
        </button>
      </div>

      {!collapsed && (
        <>
          <button className="btn-primary full" onClick={onNew}>
            <Icon name="plus" /> New document
          </button>

          <label className="search">
            <Icon name="search" size={16} />
            <input value={query} onChange={(e) => setQuery(e.target.value)} placeholder="Search" aria-label="Search history" />
          </label>

          <div className="side-scroll">
            <h3 className="side-title">Documents</h3>
            {docs.length === 0 && <p className="side-empty">No documents yet. Upload one to start.</p>}
            {docs.map((d) => (
              <button key={d.id} className={`doc-card ${d.id === activeId ? "active" : ""}`} onClick={() => onSelect(d.id)}>
                <span className="doc-card-icon"><Icon name="file" size={16} /></span>
                <span className="doc-card-text">
                  <strong>{d.name}</strong>
                  <small>{d.status === "uploading" ? "Uploading…" : d.status === "error" ? `Upload failed: ${d.error}` : d.date}</small>
                </span>
              </button>
            ))}

            <h3 className="side-title">Search history</h3>
            {shown.length === 0 && <p className="side-empty">Your questions will show up here.</p>}
            {shown.map((h) => (
              <button key={h.id} className="history-item" onClick={() => onPickHistory(h)}>
                <Icon name="chat" size={15} />
                <span>{h.q}</span>
              </button>
            ))}
          </div>
        </>
      )}
    </aside>
  );
}