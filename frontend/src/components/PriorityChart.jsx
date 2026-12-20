import React, { useEffect, useState } from "react";
import { getPriorityReport } from "../api/api";

export default function PriorityChart() {
  const [data, setData] = useState({});

  useEffect(() => {
    getPriorityReport()
      .then((res) => setData(res || {}))
      .catch(() => setData({}));
  }, []);

  const entries = Object.entries(data);

  return (
    <div className="card">
      <h3>Issues by Priority</h3>
      {entries.length === 0 ? (
        <p>No priority data yet.</p>
      ) : (
        <ul style={{ listStyle: "none", padding: 0, margin: 0 }}>
          {entries.map(([priority, count]) => (
            <li
              key={priority}
              style={{
                display: "flex",
                justifyContent: "space-between",
                padding: "6px 0",
                borderBottom: "1px solid #e2e8f0",
              }}
            >
              <span>{priority}</span>
              <strong>{count}</strong>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
