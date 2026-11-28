import React from "react";
import { TRANSLATIONS } from "../i18n/translations";
import NotificationFeed from "../components/NotificationFeed";

export default function DashboardPage({
  language,
  summary,
  onNavigate,
  onMarkNotificationRead,
  onMarkAllRead,
}) {
  const t = TRANSLATIONS[language] || TRANSLATIONS.en;

  if (!summary) {
    return <div className="card">Loading DigiTrust dashboard...</div>;
  }

  const totalAssets = Math.max(summary.total_assets, 1);
  const verifiedPct = Math.round((summary.verified_assets / totalAssets) * 100);
  const reviewPct = Math.round((summary.under_review_assets / totalAssets) * 100);
  const unverifiedPct = Math.max(0, 100 - verifiedPct - reviewPct);

  return (
    <div className="stack-lg">
      <div className="kpi-grid">
        <div className="kpi-card">
          <span className="kpi-label">{t.kpis.totalAssets}</span>
          <strong className="kpi-value">{summary.total_assets}</strong>
          <button type="button" className="kpi-link" onClick={() => onNavigate("assets")}>
            Manage Assets →
          </button>
        </div>

        <div className="kpi-card">
          <span className="kpi-label">{t.kpis.pendingTransfers}</span>
          <strong className="kpi-value amber">{summary.pending_transfers}</strong>
          <button type="button" className="kpi-link" onClick={() => onNavigate("transfers")}>
            Review Transfers →
          </button>
        </div>

        <div className="kpi-card">
          <span className="kpi-label">{t.kpis.verifiedAssets}</span>
          <strong className="kpi-value green">{summary.verified_assets}</strong>
          <button type="button" className="kpi-link" onClick={() => onNavigate("verification")}>
            Verification Queue →
          </button>
        </div>

        <div className="kpi-card">
          <span className="kpi-label">{t.kpis.completedTransfers}</span>
          <strong className="kpi-value blue">{summary.completed_transfers}</strong>
          <button type="button" className="kpi-link" onClick={() => onNavigate("tracking")}>
            View Records →
          </button>
        </div>
      </div>

      <div className="two-col-grid">
        <div className="stack-md">
          <div className="card">
            <div className="card-header">
              <div>
                <h3>Verification Overview</h3>
                <p className="muted">Simulated prototype identity & ownership status breakdown</p>
              </div>
              <button type="button" className="btn-secondary-sm" onClick={() => onNavigate("verification")}>
                Open Queue
              </button>
            </div>

            <div className="progress-stack">
              <div className="progress-row">
                <span>Verified ({summary.verified_assets})</span>
                <span>{verifiedPct}%</span>
              </div>
              <div className="progress-bar">
                <div className="progress-fill green" style={{ width: `${verifiedPct}%` }} />
              </div>

              <div className="progress-row">
                <span>Under Review ({summary.under_review_assets})</span>
                <span>{reviewPct}%</span>
              </div>
              <div className="progress-bar">
                <div className="progress-fill amber" style={{ width: `${reviewPct}%` }} />
              </div>

              <div className="progress-row">
                <span>Unverified ({summary.unverified_assets})</span>
                <span>{unverifiedPct}%</span>
              </div>
              <div className="progress-bar">
                <div className="progress-fill slate" style={{ width: `${unverifiedPct}%` }} />
              </div>
            </div>
          </div>

          <div className="card">
            <div className="card-header">
              <div>
                <h3>Recent Transfer History</h3>
                <p className="muted">Latest voice & manual transfer workflows</p>
              </div>
              <button type="button" className="btn-secondary-sm" onClick={() => onNavigate("tracking")}>
                All History
              </button>
            </div>

            <div className="table-wrap">
              <table className="data-table compact">
                <thead>
                  <tr>
                    <th>Asset</th>
                    <th>Recipient</th>
                    <th>Mode</th>
                    <th>Status</th>
                  </tr>
                </thead>
                <tbody>
                  {summary.recent_transfers.map((tr) => (
                    <tr key={tr.id}>
                      <td><strong>{tr.asset_name}</strong></td>
                      <td>{tr.recipient_name}</td>
                      <td><span className="channel-badge">{tr.initiated_via}</span></td>
                      <td>
                        <span className={`status-pill ${tr.status}`}>
                          {tr.status.replace("_", " ")}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>

        <NotificationFeed
          notifications={summary.notifications}
          onMarkRead={onMarkNotificationRead}
          onMarkAllRead={onMarkAllRead}
        />
      </div>
    </div>
  );
}
