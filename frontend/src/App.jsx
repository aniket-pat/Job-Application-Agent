import { useEffect, useState } from "react";
import "./App.css";

const COMPANIES = ["All", "Apple", "NVIDIA", "AMD", "SpaceX"];

export default function App() {
  const [jobs, setJobs] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [company, setCompany] = useState("All");
  const [keywords, setKeywords] = useState("devops,platform,sre,infrastructure");

  const fetchJobs = async () => {
    setLoading(true);
    setError(null);
    try {
      const params = new URLSearchParams({ keywords });
      if (company !== "All") params.set("company", company);
      const res = await fetch(`http://localhost:8000/api/jobs?${params}`);
      if (!res.ok) throw new Error(`Server error: ${res.status}`);
      setJobs(await res.json());
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { fetchJobs(); }, []);

  return (
    <div style={{ fontFamily: "sans-serif", padding: "2rem", maxWidth: 1100, margin: "0 auto" }}>
      <h1 style={{ marginBottom: "0.25rem" }}>Job Application Pipeline</h1>
      <p style={{ color: "#666", marginTop: 0 }}>DevOps / Platform Engineering roles at big tech & quant firms</p>

      <div style={{ display: "flex", gap: "1rem", marginBottom: "1.25rem", flexWrap: "wrap" }}>
        <select
          value={company}
          onChange={(e) => setCompany(e.target.value)}
          style={{ padding: "0.4rem 0.75rem", fontSize: 14 }}
        >
          {COMPANIES.map((c) => <option key={c}>{c}</option>)}
        </select>

        <input
          value={keywords}
          onChange={(e) => setKeywords(e.target.value)}
          placeholder="keywords (comma-separated)"
          style={{ padding: "0.4rem 0.75rem", fontSize: 14, width: 280 }}
        />

        <button
          onClick={fetchJobs}
          disabled={loading}
          style={{ padding: "0.4rem 1.25rem", fontSize: 14, cursor: "pointer" }}
        >
          {loading ? "Loading…" : "Fetch Jobs"}
        </button>
      </div>

      {error && <p style={{ color: "red" }}>Error: {error}</p>}

      {!loading && !error && (
        <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 14 }}>
          <thead>
            <tr style={{ background: "#f3f4f6", textAlign: "left" }}>
              {["Company", "Title", "Location", "Team", "Posted", "Link"].map((h) => (
                <th key={h} style={{ padding: "0.6rem 0.75rem", borderBottom: "2px solid #d1d5db" }}>{h}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {jobs.length === 0 && (
              <tr><td colSpan={6} style={{ padding: "1rem", color: "#999" }}>No jobs found.</td></tr>
            )}
            {jobs.map((job, i) => (
              <tr key={i} style={{ borderBottom: "1px solid #e5e7eb", background: i % 2 === 0 ? "#fff" : "#f9fafb" }}>
                <td style={{ padding: "0.55rem 0.75rem", fontWeight: 500 }}>{job.company}</td>
                <td style={{ padding: "0.55rem 0.75rem" }}>{job.title}</td>
                <td style={{ padding: "0.55rem 0.75rem", color: "#555" }}>{job.location || "—"}</td>
                <td style={{ padding: "0.55rem 0.75rem", color: "#555" }}>{job.team || "—"}</td>
                <td style={{ padding: "0.55rem 0.75rem", color: "#555" }}>{job.posted_on || "—"}</td>
                <td style={{ padding: "0.55rem 0.75rem" }}>
                  {job.url ? <a href={job.url} target="_blank" rel="noreferrer">View →</a> : "—"}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}

      {!loading && <p style={{ color: "#999", fontSize: 12, marginTop: "1rem" }}>{jobs.length} job(s) found</p>}
    </div>
  );
}
