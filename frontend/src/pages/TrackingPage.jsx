import React from "react";
import TransactionTracker from "../components/TransactionTracker";

export default function TrackingPage({ transfers }) {
  return <TransactionTracker transfers={transfers} />;
}
