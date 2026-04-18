import { useState } from 'react';

/**
 * LatencyBadge — Displays the RAG pipeline response latency.
 */
export default function LatencyBadge({ latencyMs }) {
  if (latencyMs === null || latencyMs === undefined) return null;

  const getColor = () => {
    if (latencyMs < 1000) return 'text-green-400 bg-green-400/10 border-green-400/25';
    if (latencyMs < 3000) return 'text-yellow-400 bg-yellow-400/10 border-yellow-400/25';
    return 'text-brand-orange bg-brand-orange/10 border-brand-orange/25';
  };

  const formatLatency = () => {
    if (latencyMs < 1000) return `${Math.round(latencyMs)}ms`;
    return `${(latencyMs / 1000).toFixed(1)}s`;
  };

  return (
    <span className={`inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-mono font-medium border ${getColor()}`}>
      <span className="relative flex h-2 w-2">
        <span className="animate-ping absolute inline-flex h-full w-full rounded-full opacity-75 bg-current"></span>
        <span className="relative inline-flex rounded-full h-2 w-2 bg-current"></span>
      </span>
      {formatLatency()}
    </span>
  );
}
