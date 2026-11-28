import React, { useCallback, useEffect, useState } from "react";
import { api } from "./services/api";
import Navbar from "./components/Navbar";
import VoiceAssistant from "./VoiceAssistant";
import DashboardPage from "./pages/DashboardPage";
import AssetsPage from "./pages/AssetsPage";
import VerificationPage from "./pages/VerificationPage";
import TransfersPage from "./pages/TransfersPage";
import TrackingPage from "./pages/TrackingPage";

export default function App() {
  const [activeTab, setActiveTab] = useState("dashboard");
  const [language, setLanguage] = useState("en");
  const [activeRole, setActiveRole] = useState("sender");
  const [summary, setSummary] = useState(null);
  const [assets, setAssets] = useState([]);
  const [transfers, setTransfers] = useState([]);
  const [transferPrefill, setTransferPrefill] = useState(null);
  const [errorBanner, setErrorBanner] = useState("");
  const [sessionId] = useState(() => `session-${Math.random().toString(36).slice(2, 9)}`);

  const refreshAll = useCallback(async () => {
    try {
      const [dashData, assetData, transferData] = await Promise.all([
        api.getDashboard(),
        api.getAssets(),
        api.getTransfers(),
      ]);
      setSummary(dashData);
      setAssets(assetData);
      setTransfers(transferData);
      setErrorBanner("");
    } catch (err) {
      setErrorBanner(`Unable to reach DigiTrust backend: ${err.message}`);
    }
  }, []);

  useEffect(() => {
    refreshAll();
  }, [refreshAll]);

  const handleVoiceAction = async (action) => {
    if (!action) return;
    if (action.type === "SET_LANGUAGE" && action.language) {
      setLanguage(action.language);
    }
    if (action.type === "PREFILL_TRANSFER" && action.slots) {
      setTransferPrefill(action.slots);
      setActiveTab("transfers");
    }
    if (action.type === "TRANSFER_CREATED") {
      await refreshAll();
      setActiveTab(action.route || "transfers");
    }
    if (action.type === "REFRESH_DATA") {
      await refreshAll();
      if (action.route) setActiveTab(action.route);
    }
    if (action.type === "NAVIGATE" && action.route) {
      setActiveTab(action.route);
    }
  };

  const handleStartTransferFromAsset = (asset) => {
    setTransferPrefill({ asset_id: asset.id, asset_name: asset.name });
    setActiveTab("transfers");
  };

  const handleMarkNotificationRead = async (id) => {
    await api.markNotificationRead(id);
    refreshAll();
  };

  const handleMarkAllRead = async () => {
    await api.markAllNotificationsRead();
    refreshAll();
  };

  const unreadCount = summary?.notifications?.filter((n) => !n.is_read).length || 0;

  return (
    <div className="app-shell">
      <Navbar
        activeTab={activeTab}
        onTabChange={setActiveTab}
        language={language}
        onLanguageChange={setLanguage}
        activeRole={activeRole}
        onRoleChange={setActiveRole}
        unreadCount={unreadCount}
      />

      {errorBanner && <div className="global-error">{errorBanner}</div>}

      <div className="workspace-layout">
        <main className="main-content">
          {activeTab === "dashboard" && (
            <DashboardPage
              language={language}
              summary={summary}
              onNavigate={setActiveTab}
              onMarkNotificationRead={handleMarkNotificationRead}
              onMarkAllRead={handleMarkAllRead}
            />
          )}
          {activeTab === "assets" && (
            <AssetsPage
              assets={assets}
              onRefresh={refreshAll}
              onStartTransfer={handleStartTransferFromAsset}
            />
          )}
          {activeTab === "verification" && (
            <VerificationPage
              assets={assets}
              transfers={transfers}
              onRefresh={refreshAll}
            />
          )}
          {activeTab === "transfers" && (
            <TransfersPage
              assets={assets}
              transfers={transfers}
              prefill={transferPrefill}
              activeRole={activeRole}
              onRefresh={refreshAll}
              onGoToVerification={() => setActiveTab("verification")}
            />
          )}
          {activeTab === "tracking" && <TrackingPage transfers={transfers} />}
        </main>

        <VoiceAssistant
          language={language}
          onLanguageChange={setLanguage}
          onVoiceAction={handleVoiceAction}
          sessionId={sessionId}
        />
      </div>
    </div>
  );
}
