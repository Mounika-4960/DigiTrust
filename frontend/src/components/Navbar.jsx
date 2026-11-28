import React from "react";
import { LANGUAGES, TRANSLATIONS } from "../i18n/translations";

export default function Navbar({
  activeTab,
  onTabChange,
  language,
  onLanguageChange,
  activeRole,
  onRoleChange,
  unreadCount,
}) {
  const t = TRANSLATIONS[language] || TRANSLATIONS.en;
  const tabs = [
    { id: "dashboard", label: t.nav.dashboard },
    { id: "assets", label: t.nav.assets },
    { id: "verification", label: t.nav.verification },
    { id: "transfers", label: t.nav.transfers },
    { id: "tracking", label: t.nav.tracking },
  ];

  return (
    <header className="topbar">
      <div className="topbar-banner">
        <span>🛡️ {t.prototypeNotice}</span>
        <span>Unread Alerts: {unreadCount}</span>
      </div>

      <div className="topbar-main">
        <div className="brand-block">
          <div className="brand-logo">DT</div>
          <div>
            <h1>DigiTrust</h1>
            <p>{t.brandSubtitle}</p>
          </div>
        </div>

        <nav className="nav-tabs" aria-label="Primary Navigation">
          {tabs.map((tab) => (
            <button
              key={tab.id}
              type="button"
              className={`nav-tab ${activeTab === tab.id ? "active" : ""}`}
              onClick={() => onTabChange(tab.id)}
            >
              {tab.label}
            </button>
          ))}
        </nav>

        <div className="topbar-controls">
          <label className="control-select">
            <span>Role</span>
            <select value={activeRole} onChange={(e) => onRoleChange(e.target.value)}>
              <option value="sender">Sender (Mounika)</option>
              <option value="verifier">Verifier (Prototype Admin)</option>
              <option value="recipient">Recipient (Ravi / Ananya)</option>
            </select>
          </label>

          <label className="control-select">
            <span>Language</span>
            <select value={language} onChange={(e) => onLanguageChange(e.target.value)}>
              {LANGUAGES.map((l) => (
                <option key={l.code} value={l.code}>
                  {l.label} ({l.native})
                </option>
              ))}
            </select>
          </label>
        </div>
      </div>
    </header>
  );
}
