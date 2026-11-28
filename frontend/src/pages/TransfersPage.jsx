import React from "react";
import TransferModal from "../components/TransferModal";

export default function TransfersPage({
  assets,
  transfers,
  prefill,
  activeRole,
  onRefresh,
  onGoToVerification,
}) {
  return (
    <TransferModal
      assets={assets}
      transfers={transfers}
      prefill={prefill}
      activeRole={activeRole}
      onRefresh={onRefresh}
      onGoToVerification={onGoToVerification}
    />
  );
}
