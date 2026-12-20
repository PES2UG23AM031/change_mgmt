import React, { useEffect, useState } from "react";
import { getIssues } from "../api/api";

export default function DashboardCards() {
  const [counts, setCounts] = useState({
    TOTAL: 0,
    OPEN: 0,
    IN_PROGRESS: 0,
    BREACHED: 0,
  });

  useEffect(() => {
    getIssues()
      .then((data) => {
        const list = Array.isArray(data) ? data : [];
        const next = { TOTAL: list.length, OPEN: 0, IN_PROGRESS: 0, BREACHED: 0 };
        list.forEach((it) => {
          if (it.status === "OPEN") next.OPEN += 1;
          if (it.status === "IN_PROGRESS") next.IN_PROGRESS += 1;
          if (it.sla_state === "BREACHED") next.BREACHED += 1;
        });
        setCounts(next);
      })
      .catch(() => {});
  }, []);

  const cards = [
    { label: "Total Issues", value: counts.TOTAL },
    { label: "Open", value: counts.OPEN },
    { label: "In Progress", value: counts.IN_PROGRESS },
    { label: "SLA Breached", value: counts.BREACHED },
  ];

  return (
    <div className="reports-grid" style={{ marginBottom: 16 }}>
      {cards.map((card) => (
        <div className="card" key={card.label}>
          <div style={{ fontSize: 13, color: "#64748b" }}>{card.label}</div>
          <div style={{ fontSize: 28, fontWeight: 700 }}>{card.value}</div>
        </div>
      ))}
    </div>
  );
}
