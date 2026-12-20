import React, { useState } from "react";
import api from "../api/api";

export default function ReportGenerator() {
  const [msg, setMsg] = useState("");
  const [msgType, setMsgType] = useState("");

  async function downloadCSV() {
    try {
      const res = await api.get("/reports/export", { responseType: "blob" });
      const blob =
        res.data instanceof Blob
          ? res.data
          : new Blob([res.data], { type: "text/csv" });
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "cms_report.csv";
      a.click();
      window.URL.revokeObjectURL(url);
      setMsg("Report downloaded successfully.");
      setMsgType("success");
    } catch {
      setMsg("Failed to download report.");
      setMsgType("error");
    }
  }

  return (
    <div className="card">
      <h3>Export Reports</h3>
      <p>Download all issue data, status, priority, and SLA states as a CSV file.</p>
      <button type="button" onClick={downloadCSV}>
        Download CSV
      </button>
      {msg && (
        <p style={{ color: msgType === "error" ? "#dc2626" : "#16a34a" }}>{msg}</p>
      )}
    </div>
  );
}
