import React, { useState } from "react";
import { api } from "../services/api";

const FILTERS = [
  { id: "all", label: "All Records" },
  { id: "pending", label: "Pending Transfers" },
  { id: "accepted", label: "Accepted" },
  { id: "rejected", label: "Rejected" },
  { id: "completed", label: "Completed Records" },
];

export default function TransactionTracker({ transfers }) {
  const [filter, setFilter] = useState("all");
  const [selectedTransfer, setSelectedTransfer] = useState(null);
  const [timeline, setTimeline] = useState([]);
  const [loadingTimeline, setLoadingTimeline] = useState(false);

  const filtered = transfers.filter((t) => {
    if (filter === "all") return true;
    if (filter === "pending") return t.status === "pending_verification" || t.status === "pending_consent";
    return t.status === filter;
  });

  const openTimeline = async (tr) => {
    setSelectedTransfer(tr);
    setLoadingTimeline(true);
    try {
      const events = await api.getTransferTimeline(tr.id);
      setTimeline(events);
    } catch {
      setTimeline([]);
    } finally {
      setLoadingTimeline(false);
    }
  };

  return (
    <div className="stack-lg">
      <div className="card">
        <div className="card-header">
          <div>
            <h3>Transaction Tracking & Completed Records</h3>
            <p className="muted">Inspect pending, accepted, rejected, and finalized ownership transfers</p>
          </div>
        </div>

        <div className="filter-row">
          {FILTERS.map((f) => (
            <button
              key={f.id}
              type="button"
              className={`filter-pill ${filter === f.id ? "active" : ""}`}
              onClick={() => setFilter(f.id)}
            >
              {f.label}
            </button>
          ))}
        </div>

        <div className="table-wrap">
          <table className="data-table">
            <thead>
              <tr>
                <th>ID</th>
                <th>Digital Asset</th>
                <th>Sender → Recipient</th>
                <th>Channel</th>
                <th>Status</th>
                <th>Updated</th>
                <th>Audit Trail</th>
              </tr>
            </thead>
            <tbody>
              {filtered.length === 0 ? (
                <tr>
                  <td colSpan={7} className="muted center">
                    No transfers match this filter.
                  </td>
                </tr>
              ) : (
                filtered.map((tr) => (
                  <tr key={tr.id}>
                    <td>#{tr.id}</td>
                    <td>
                      <strong>{tr.asset_name}</strong>
                      <div className="muted small">{tr.asset_type}</div>
                    </td>
                    <td>
                      {tr.sender_name} → <strong>{tr.recipient_name}</strong>
                    </td>
                    <td>
                      <span className="channel-badge">{tr.initiated_via}</span>
                    </td>
                    <td>
                      <span className={`status-pill ${tr.status}`}>
                        {tr.status.replace("_", " ")}
                      </span>
                    </td>
                    <td className="small">{new Date(tr.updated_at).toLocaleString()}</td>
                    <td>
                      <button
                        type="button"
                        className="btn-secondary-sm"
                        onClick={() => openTimeline(tr)}
                      >
                        View Timeline
                      </button>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>

      {selectedTransfer && (
        <div className="card">
          <div className="card-header">
            <div>
              <h3>Audit Timeline — Transfer #{selectedTransfer.id} ({selectedTransfer.asset_name})</h3>
              <p className="muted">
                {selectedTransfer.transfer_hash
                  ? `Record SHA-256: ${selectedTransfer.transfer_hash}`
                  : "Record hash generated upon completion"}
              </p>
            </div>
            <button
              type="button"
              className="btn-secondary-sm"
              onClick={() => setSelectedTransfer(null)}
            >
              Close
            </button>
          </div>

          {selectedTransfer.rejection_reason && (
            <div className="warn-banner">
              <strong>Rejection Reason:</strong> {selectedTransfer.rejection_reason}
            </div>
          )}

          {loadingTimeline ? (
            <p className="muted">Loading audit events...</p>
          ) : timeline.length === 0 ? (
            <p className="muted">No audit events recorded.</p>
          ) : (
            <ol className="timeline-list">
              {timeline.map((ev) => (
                <li key={ev.id} className="timeline-item">
                  <div className="timeline-dot" />
                  <div>
                    <strong>{ev.action}</strong> <span className="muted small">by {ev.actor}</span>
                    <p>{ev.details}</p>
                    <span className="timestamp">{new Date(ev.created_at).toLocaleString()}</span>
                  </div>
                </li>
              ))}
            </ol>
          )}
        </div>
      )}
    </div>
  );
}
