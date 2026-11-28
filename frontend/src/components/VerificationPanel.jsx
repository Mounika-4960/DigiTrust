import React, { useState } from "react";
import { api } from "../services/api";

export default function VerificationPanel({ assets, transfers, onRefresh }) {
  const [notesByAsset, setNotesByAsset] = useState({});
  const [notesByTransfer, setNotesByTransfer] = useState({});
  const [statusMsg, setStatusMsg] = useState("");

  const pendingTransfers = transfers.filter((t) => t.status === "pending_verification");

  const handleReviewAsset = async (assetId, decision) => {
    try {
      await api.reviewAssetVerification(assetId, {
        decision,
        reviewer_name: "DigiTrust Verifier (Simulated)",
        notes: notesByAsset[assetId] || "",
      });
      setStatusMsg(`Asset #${assetId} marked as ${decision}.`);
      onRefresh();
    } catch (err) {
      setStatusMsg(`Verification failed: ${err.message}`);
    }
  };

  const handleVerifyTransfer = async (transferId, decision) => {
    try {
      await api.verifyTransfer(transferId, {
        decision,
        reviewer_name: "DigiTrust Verifier (Simulated)",
        notes: notesByTransfer[transferId] || "",
      });
      setStatusMsg(`Transfer #${transferId} verification updated to ${decision}.`);
      onRefresh();
    } catch (err) {
      setStatusMsg(`Transfer verification error: ${err.message}`);
    }
  };

  return (
    <div className="stack-lg">
      <div className="prototype-callout">
        <strong>Simulated Prototype Identity Verification:</strong> In this hackathon prototype,
        sender identity (e.g., <code>SIM-ID-IN-4821</code>) and registrar/platform proof files are
        manually reviewed by a prototype verifier before recipient consent is unlocked.
      </div>

      {statusMsg && <div className="info-banner">{statusMsg}</div>}

      <div className="card">
        <div className="card-header">
          <div>
            <h3>Pending Transfer Verification Queue ({pendingTransfers.length})</h3>
            <p className="muted">Verify sender identity & evidence before sending to recipient for consent</p>
          </div>
        </div>

        {pendingTransfers.length === 0 ? (
          <p className="muted">No transfers currently awaiting ownership verification.</p>
        ) : (
          <div className="verification-grid">
            {pendingTransfers.map((tr) => {
              const linkedAsset = assets.find((a) => a.id === tr.asset_id);
              return (
                <div key={tr.id} className="verify-card highlight">
                  <div className="verify-top">
                    <div>
                      <span className="type-chip">Transfer #{tr.id} • via {tr.initiated_via}</span>
                      <h4>{tr.asset_name} → {tr.recipient_name}</h4>
                    </div>
                    <span className="status-pill pending_verification">Pending Verification</span>
                  </div>

                  <div className="detail-grid">
                    <div>
                      <span className="label">Sender Details</span>
                      <p>{tr.sender_name} ({tr.sender_email})</p>
                      <p className="muted small">Simulated ID: {linkedAsset?.owner_sim_id || "SIM-ID-IN-4821"}</p>
                    </div>
                    <div>
                      <span className="label">Ownership Evidence</span>
                      {linkedAsset?.proof_filename ? (
                        <>
                          <a
                            href={api.getProofDownloadUrl(linkedAsset.id)}
                            target="_blank"
                            rel="noreferrer"
                            className="link-inline"
                          >
                            📄 {linkedAsset.proof_filename}
                          </a>
                          <p className="muted small">SHA-256: {linkedAsset.proof_hash?.slice(0, 18)}...</p>
                        </>
                      ) : (
                        <p className="muted small">Asset details on file (prototype)</p>
                      )}
                    </div>
                  </div>

                  <p className="conditions-box">
                    <strong>Conditions:</strong> {tr.conditions}
                  </p>

                  <input
                    type="text"
                    placeholder="Reviewer note (optional)..."
                    value={notesByTransfer[tr.id] || ""}
                    onChange={(e) =>
                      setNotesByTransfer({ ...notesByTransfer, [tr.id]: e.target.value })
                    }
                  />

                  <div className="action-row">
                    <button
                      type="button"
                      className="btn-success"
                      onClick={() => handleVerifyTransfer(tr.id, "verified")}
                    >
                      ✓ Approve Verification (Send to Recipient)
                    </button>
                    <button
                      type="button"
                      className="btn-danger-outline"
                      onClick={() => handleVerifyTransfer(tr.id, "rejected")}
                    >
                      ✕ Reject Verification
                    </button>
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </div>

      <div className="card">
        <div className="card-header">
          <div>
            <h3>Asset Ownership Verification Registry ({assets.length})</h3>
            <p className="muted">Manual prototype verification of asset proof documents</p>
          </div>
        </div>

        <div className="verification-grid">
          {assets.map((asset) => (
            <div key={asset.id} className="verify-card">
              <div className="verify-top">
                <div>
                  <span className="type-chip">{asset.asset_type}</span>
                  <h4>{asset.name}</h4>
                </div>
                <span className={`status-pill ${asset.verification_status}`}>
                  {asset.verification_status.replace("_", " ")}
                </span>
              </div>

              <div className="detail-grid">
                <div>
                  <span className="label">Sender / Owner</span>
                  <p>{asset.owner_name}</p>
                  <p className="muted small">{asset.owner_sim_id} (Simulated)</p>
                </div>
                <div>
                  <span className="label">Evidence Document</span>
                  {asset.proof_filename ? (
                    <a
                      href={api.getProofDownloadUrl(asset.id)}
                      target="_blank"
                      rel="noreferrer"
                      className="link-inline"
                    >
                      📄 {asset.proof_filename}
                    </a>
                  ) : (
                    <p className="muted small">No proof uploaded yet</p>
                  )}
                </div>
              </div>

              {asset.verification_notes && (
                <p className="muted small">Notes: {asset.verification_notes}</p>
              )}

              <input
                type="text"
                placeholder="Manual verification remarks..."
                value={notesByAsset[asset.id] || ""}
                onChange={(e) =>
                  setNotesByAsset({ ...notesByAsset, [asset.id]: e.target.value })
                }
              />

              <div className="action-row">
                <button
                  type="button"
                  className="btn-success-sm"
                  onClick={() => handleReviewAsset(asset.id, "verified")}
                >
                  Approve
                </button>
                <button
                  type="button"
                  className="btn-secondary-sm"
                  onClick={() => handleReviewAsset(asset.id, "under_review")}
                >
                  Mark Under Review
                </button>
                <button
                  type="button"
                  className="btn-danger-sm"
                  onClick={() => handleReviewAsset(asset.id, "rejected")}
                >
                  Reject
                </button>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
