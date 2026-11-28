import React, { useState } from "react";
import { api } from "../services/api";

const ASSET_TYPES = [
  "Domain",
  "Social Account",
  "Code Repository",
  "Software License",
  "Cloud Account",
  "Digital Media / IP",
];

export default function AssetManager({ assets, onRefresh, onStartTransfer }) {
  const [form, setForm] = useState({
    name: "",
    asset_type: "Domain",
    identifier: "",
    owner_name: "Mounika Sharma",
    owner_email: "mounika.sharma@example.in",
    owner_sim_id: "SIM-ID-IN-4821",
    ownership_details: "",
  });
  const [proofFile, setProofFile] = useState(null);
  const [submitting, setSubmitting] = useState(false);
  const [feedback, setFeedback] = useState("");

  const handleSubmit = async (e) => {
    e.preventDefault();
    setSubmitting(true);
    setFeedback("");
    try {
      const created = await api.createAsset(form);
      if (proofFile) {
        await api.uploadAssetProof(created.id, proofFile);
      }
      setForm({
        name: "",
        asset_type: "Domain",
        identifier: "",
        owner_name: "Mounika Sharma",
        owner_email: "mounika.sharma@example.in",
        owner_sim_id: "SIM-ID-IN-4821",
        ownership_details: "",
      });
      setProofFile(null);
      setFeedback(`Added '${created.name}' successfully.`);
      onRefresh();
    } catch (err) {
      setFeedback(`Error: ${err.message}`);
    } finally {
      setSubmitting(false);
    }
  };

  const handleUploadExisting = async (assetId, file) => {
    if (!file) return;
    try {
      await api.uploadAssetProof(assetId, file);
      setFeedback("Proof document uploaded and queued for manual verification.");
      onRefresh();
    } catch (err) {
      setFeedback(`Upload failed: ${err.message}`);
    }
  };

  return (
    <div className="two-col-grid">
      <div className="card">
        <div className="card-header">
          <div>
            <h3>Add Digital Asset</h3>
            <p className="muted">Register ownership details and attach proof documents</p>
          </div>
        </div>

        <form className="form-stack" onSubmit={handleSubmit}>
          <label>
            Asset Name
            <input
              required
              placeholder="e.g., mounika.in or @brand_handle"
              value={form.name}
              onChange={(e) => setForm({ ...form, name: e.target.value })}
            />
          </label>

          <div className="form-row">
            <label>
              Asset Type
              <select
                value={form.asset_type}
                onChange={(e) => setForm({ ...form, asset_type: e.target.value })}
              >
                {ASSET_TYPES.map((t) => (
                  <option key={t} value={t}>
                    {t}
                  </option>
                ))}
              </select>
            </label>

            <label>
              Identifier / URL / Handle
              <input
                required
                placeholder="https://mounika.in"
                value={form.identifier}
                onChange={(e) => setForm({ ...form, identifier: e.target.value })}
              />
            </label>
          </div>

          <div className="form-row">
            <label>
              Owner Name
              <input
                required
                value={form.owner_name}
                onChange={(e) => setForm({ ...form, owner_name: e.target.value })}
              />
            </label>

            <label>
              Owner Email
              <input
                required
                type="email"
                value={form.owner_email}
                onChange={(e) => setForm({ ...form, owner_email: e.target.value })}
              />
            </label>
          </div>

          <label>
            Ownership Details & Registrar Notes
            <textarea
              rows={3}
              placeholder="Registrar, account creation date, license key reference..."
              value={form.ownership_details}
              onChange={(e) => setForm({ ...form, ownership_details: e.target.value })}
            />
          </label>

          <label>
            Upload Proof Document (PDF, PNG, JPG, TXT)
            <input
              type="file"
              onChange={(e) => setProofFile(e.target.files?.[0] || null)}
            />
          </label>

          {feedback && <div className="info-banner">{feedback}</div>}

          <button type="submit" className="btn-primary" disabled={submitting}>
            {submitting ? "Saving Asset..." : "Register Digital Asset"}
          </button>
        </form>
      </div>

      <div className="card">
        <div className="card-header">
          <div>
            <h3>Registered Digital Assets ({assets.length})</h3>
            <p className="muted">Sample prototype assets with simulated identity IDs</p>
          </div>
        </div>

        <div className="asset-list">
          {assets.map((asset) => (
            <div key={asset.id} className="asset-card">
              <div className="asset-card-top">
                <div>
                  <span className="type-chip">{asset.asset_type}</span>
                  <h4>{asset.name}</h4>
                  <p className="muted small">{asset.identifier}</p>
                </div>
                <span className={`status-pill ${asset.verification_status}`}>
                  {asset.verification_status.replace("_", " ")}
                </span>
              </div>

              <p className="asset-details">{asset.ownership_details || "No additional notes."}</p>

              <div className="asset-meta">
                <span>Owner: <strong>{asset.owner_name}</strong> ({asset.owner_sim_id})</span>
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
                  <label className="upload-inline">
                    <span>+ Upload Proof</span>
                    <input
                      type="file"
                      hidden
                      onChange={(e) => handleUploadExisting(asset.id, e.target.files?.[0])}
                    />
                  </label>
                )}
              </div>

              <div className="asset-actions">
                <button
                  type="button"
                  className="btn-secondary-sm"
                  onClick={() => onStartTransfer(asset)}
                >
                  Initiate Transfer →
                </button>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
