import React from "react";
import AssetManager from "../components/AssetManager";

export default function AssetsPage({ assets, onRefresh, onStartTransfer }) {
  return (
    <AssetManager
      assets={assets}
      onRefresh={onRefresh}
      onStartTransfer={onStartTransfer}
    />
  );
}
