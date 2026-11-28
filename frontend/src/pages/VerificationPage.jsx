import React from "react";
import VerificationPanel from "../components/VerificationPanel";

export default function VerificationPage({ assets, transfers, onRefresh }) {
  return (
    <VerificationPanel
      assets={assets}
      transfers={transfers}
      onRefresh={onRefresh}
    />
  );
}
