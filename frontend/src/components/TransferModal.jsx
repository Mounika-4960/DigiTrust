import React, { useEffect, useState } from "react";
import { api } from "../services/api";

export default function TransferModal({
  assets,
  transfers,
  prefill,
  activeRole,
  onRefresh,
  onGoToVerification,
}) {
  const [form, setForm] = useState({
    asset_id: assets[0]?.id || "",
    recipient_name: "Ravi Kumar",
    recipient_email: "ravi.kumar@example.in",
    recipient_sim_id: "SIM-ID-IN-9034",
    conditions: "Full ownership handover including registrar auth code and DNS control within 24 hours.",
    sender_confirmed: true,
  });
  const [rejectReason, setRejectReason] = useState({});
  const [message, setMessage] = useState("");
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    if (prefill?.asset_id) {
      setForm((prev) => ({
        ...prev,
        asset_id: prefill.asset_id,
        recipient_name: prefill.recipient_name || prev.recipient_name,
      }));
    } else if (!form.asset_id && assets.length > 0) {
      setForm((prev) => ({ ...prev, asset_id: assets[0].id }));
    }
  }, [prefill, assets]);

  const awaitingConsent = transfers.filter((t) => t.status === "pending_consent");
  const awaitingVerify = transfers.filter((t) => t.status === "pending_verification");

  const handleCreateTransfer = async (e) => {
    e.preventDefault();
    if (!form.sender_confirmed) {
      setMessage("Please confirm sender authorization before submitting.");
      return;
    }
    setSubmitting(true);
    setMessage("");
    try {
      const created = await api.createTransfer({
        asset_id: Number(form.asset_id),
        recipient_name: form.recipient_name,
        recipient_email: form.recipient_email,
        recipient_sim_id: form.recipient_sim_id,
        conditions: form.conditions,
        sender_confirmed: form.sender_confirmed,
        initiated_via: "manual",
      });
      setMessage(`Transfer #${created.id} created and sent to Verification Queue.`);
      onRefresh();
    } catch (err) {
      setMessage(`Error: ${err.message}`);
    } finally {
      setSubmitting(false);
    }
  };

  const handleConsent = async (transferId, decision, recipientName) => {
    try {
      await api.consentTransfer(transferId, {
        decision,
        actor_name: recipientName,
        reason: decision === "reject" ? rejectReason[transferId] || "Declined by recipient." : null,
      });
      setMessage(
        decision === "accept"
          ? `Transfer #${transferId} accepted! Ownership transferred to ${recipientName}.`
          : `Transfer #${transferId} was rejected by ${recipientName}.`
      );
      onRefresh();
    } catch (err) {
      setMessage(`Consent update failed: ${err.message}`);
    }
  };

  return (
    <div className="two-col-grid">
      <div className="card">
        <div className="card-header">
          <div>
            <h3>Initiate Digital Asset Transfer</h3>
            <p className="muted">Define recipient information, conditions & sender confirmation</p>
          </div>
        </div>

        <form className="form-stack" onSubmit={handleCreateTransfer}>
          <label>
            Select Digital Asset
            <select
              value={form.asset_id}
              onChange={(e) => setForm({ ...form, asset_id: e.target.value })}
              required
            >
              {assets.map((a) => (
                <option key={a.id} value={a.id}>
                  {a.name} ({a.asset_type} — {a.owner_name})
                </option>
              ))}
            </select>
          </label>

          <div className="form-row">
            <label>
              Recipient Name
              <input
                required
                value={form.recipient_name}
                onChange={(e) => setForm({ ...form, recipient_name: e.target.value })}
              />
            </label>

            <label>
              Recipient Email
              <input
                required
                type="email"
                value={form.recipient_email}
                onChange={(e) => setForm({ ...form, recipient_email: e.target.value })}
              />
            </label>
          </div>

          <label>
            Recipient Simulated ID
            <input
              value={form.recipient_sim_id}
              onChange={(e) => setForm({ ...form, recipient_sim_id: e.target.value })}
            />
          </label>

          <label>
            Transfer Conditions & Handover Terms
            <textarea
              rows={3}
              required
              value={form.conditions}
              onChange={(e) => setForm({ ...form, conditions: e.target.value })}
            />
          </label>

          <label className="checkbox-row">
            <input
              type="checkbox"
              checked={form.sender_confirmed}
              onChange={(e) => setForm({ ...form, sender_confirmed: e.target.checked })}
            />
            <span>
              I confirm ownership and authorize initiating this digital asset transfer under the stated terms.
            </span>
          </label>

          {message && <div className="info-banner">{message}</div>}

          <button type="submit" className="btn-primary" disabled={submitting}>
            {submitting ? "Submitting..." : "Confirm & Request Transfer"}
          </button>
        </form>
      </div>

      <div className="stack-md">
        <div className="card">
          <div className="card-header">
            <div>
              <h3>Recipient Consent Inbox ({awaitingConsent.length})</h3>
              <p className="muted">
                Active Role: <strong>{activeRole.toUpperCase()}</strong> — Recipient reviews terms to accept or reject
              </p>
            </div>
          </div>

          {awaitingConsent.length === 0 ? (
            <p className="muted">No verified transfers awaiting recipient consent right now.</p>
          ) : (
            <div className="stack-sm">
              {awaitingConsent.map((tr) => (
                <div key={tr.id} className="consent-card">
                  <div className="verify-top">
                    <div>
                      <span className="type-chip">Transfer #{tr.id} • Verified</span>
                      <h4>{tr.asset_name}</h4>
                      <p className="muted small">
                        From <strong>{tr.sender_name}</strong> → To <strong>{tr.recipient_name}</strong>
                      </p>
                    </div>
                    <span className="status-pill pending_consent">Awaiting Consent</span>
                  </div>

                  <p className="conditions-box">
                    <strong>Terms:</strong> {tr.conditions}
                  </p>

                  <input
                    type="text"
                    placeholder="Optional rejection reason..."
                    value={rejectReason[tr.id] || ""}
                    onChange={(e) =>
                      setRejectReason({ ...rejectReason, [tr.id]: e.target.value })
                    }
                  />

                  <div className="action-row">
                    <button
                      type="button"
                      className="btn-success"
                      onClick={() => handleConsent(tr.id, "accept", tr.recipient_name)}
                    >
                      ✓ Accept Ownership Transfer
                    </button>
                    <button
                      type="button"
                      className="btn-danger-outline"
                      onClick={() => handleConsent(tr.id, "reject", tr.recipient_name)}
                    >
                      ✕ Reject Transfer
                    </button>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        {awaitingVerify.length > 0 && (
          <div className="card subtle-card">
            <div className="card-header">
              <div>
                <h4>Awaiting Verification ({awaitingVerify.length})</h4>
                <p className="muted small">
                  Newly created transfers must pass prototype ownership verification before recipient consent.
                </p>
              </div>
              <button type="button" className="btn-secondary-sm" onClick={onGoToVerification}>
                Open Verification →
              </button>
            </div>
            {awaitingVerify.map((tr) => (
              <div key={tr.id} className="mini-row">
                <span>#{tr.id} {tr.asset_name} → {tr.recipient_name}</span>
                <span className="status-pill pending_verification">Pending Verification</span>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
