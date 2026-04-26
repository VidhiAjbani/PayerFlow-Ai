import { useState } from "react";
import "./App.css";

function App() {
  const [form, setForm] = useState({
    patient_name: "Sarah Johnson",
    dob: "04/12/1988",
    member_id: "AET123456",
    payer: "Aetna",
    cpt_code: "97110",
    provider_npi: "1234567890",
    scenario: "clean",
  });

  const [result, setResult] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [history, setHistory] = useState<any[]>([]);
  const [reviewQueue, setReviewQueue] = useState<any[]>([]);

  const runVerification = async () => {
    try {
      setLoading(true);
      setResult(null);

      const res = await fetch("http://localhost:8000/run-verification", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(form),
      });

      if (!res.ok) throw new Error("Backend request failed");

      const data = await res.json();
      setResult(data);

      await loadHistory();
      await loadReviewQueue();
    } catch (error) {
      console.error(error);
      alert("Backend is not responding. Make sure FastAPI is running on port 8000.");
    } finally {
      setLoading(false);
    }
  };

  const loadHistory = async () => {
    const res = await fetch("http://localhost:8000/history");
    const data = await res.json();
    setHistory(data);
  };

  const loadReviewQueue = async () => {
    const res = await fetch("http://localhost:8000/review-queue");
    const data = await res.json();
    setReviewQueue(data);
  };

  return (
    <div className="page">
      <section className="hero">
        <div>
          <p className="eyebrow">Agentic Healthcare Automation</p>
          <h1>PayerFlowAI</h1>
          <p className="subtitle">
            A full-stack RCM workflow system that simulates payer portal checks,
            voice-call extraction, validation, and admin task orchestration.
          </p>
        </div>

        <div className="heroStats">
          <div>
            <strong>4</strong>
            <span>Agents</span>
          </div>
          <div>
            <strong>3</strong>
            <span>Scenarios</span>
          </div>
          <div>
            <strong>RCM</strong>
            <span>Workflow</span>
          </div>
        </div>
      </section>

      <main className="layout">
        <section className="card">
          <h2>Patient & Workflow Details</h2>

          {Object.entries(form)
            .filter(([key]) => key !== "scenario")
            .map(([key, value]) => (
              <label className="field" key={key}>
                <span>{key.replaceAll("_", " ").toUpperCase()}</span>
                <input
                  value={value}
                  onChange={(e) =>
                    setForm({ ...form, [key]: e.target.value })
                  }
                />
              </label>
            ))}

          <label className="field">
            <span>DEMO SCENARIO</span>
            <select
              value={form.scenario}
              onChange={(e) => setForm({ ...form, scenario: e.target.value })}
            >
              <option value="clean">Clean verification</option>
              <option value="conflict">Conflict between portal and call</option>
              <option value="missing">Missing benefits information</option>
            </select>
          </label>

          <button onClick={runVerification} disabled={loading}>
            {loading ? "Running Agent Workflow..." : "Run Verification"}
          </button>

          <div className="secondaryActions">
            <button className="secondaryButton" onClick={loadHistory}>
              Load History
            </button>

            <button className="secondaryButton" onClick={loadReviewQueue}>
              Load Review Queue
            </button>
          </div>
        </section>

        <section className="card">
          <h2>Agent Workflow</h2>

          <div className="timeline">
            <div className="step">
              <b>01</b>
              <div>
                <h3>Browser Agent</h3>
                <p>Simulates payer portal eligibility and benefits lookup.</p>
              </div>
            </div>

            <div className="step">
              <b>02</b>
              <div>
                <h3>Voice Agent</h3>
                <p>Extracts structured data from a payer-call transcript.</p>
              </div>
            </div>

            <div className="step">
              <b>03</b>
              <div>
                <h3>Validation Agent</h3>
                <p>Detects missing fields, conflicting data, and uncertainty.</p>
              </div>
            </div>

            <div className="step">
              <b>04</b>
              <div>
                <h3>Summary Agent</h3>
                <p>Generates provider-ready output and admin next steps.</p>
              </div>
            </div>
          </div>
        </section>
      </main>

      {result && (
        <section className="results">
          {result.validation_result.needs_human_review && (
            <div className="alertCard">
              <strong>Human Review Required</strong>
              <p>{result.validation_result.review_reason}</p>
            </div>
          )}

          <div className="summaryCard">
            <p className="eyebrow dark">Provider Summary</p>
            <h2>Verification Completed</h2>
            <pre>{result.provider_summary.summary}</pre>
          </div>

          <div className="card">
            <h2>CallOps Console</h2>

            <div className="callBox">
              <h3>Call Summary</h3>
              <p><b>Record ID:</b> {result.record_id}</p>
              <p><b>Payer:</b> {result.patient.payer}</p>
              <p><b>Status:</b> Completed</p>
              <p><b>Reference:</b> {result.validation_result.reference_number || "Unavailable"}</p>
              <p><b>Human Review:</b> {String(result.validation_result.needs_human_review)}</p>
            </div>

            <div className="callBox">
              <h3>Voice Transcript</h3>
              <pre>{result.voice_agent_result.transcript}</pre>
            </div>

            <div className="callBox">
              <h3>Admin Task</h3>
              {result.validation_result.needs_human_review ? (
                <p className="error">
                  Route to human review queue → {result.validation_result.review_reason}
                </p>
              ) : (
                <p className="success">
                  Task ready → Send benefits verification summary to provider.
                </p>
              )}
            </div>
          </div>

          <div className="resultGrid">
            <div className="card small">
              <h2>Portal Agent Output</h2>
              <pre>{JSON.stringify(result.portal_agent_result, null, 2)}</pre>
            </div>

            <div className="card small">
              <h2>Voice Agent Output</h2>
              <pre>{JSON.stringify(result.voice_agent_result, null, 2)}</pre>
            </div>

            <div className="card small wide">
              <h2>Validation Layer</h2>
              <pre>{JSON.stringify(result.validation_result, null, 2)}</pre>
            </div>
          </div>
        </section>
      )}

      {history.length > 0 && (
        <section className="card">
          <h2>Workflow History</h2>
          <div className="tableWrap">
            <table>
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Patient</th>
                  <th>Payer</th>
                  <th>CPT</th>
                  <th>Scenario</th>
                  <th>Status</th>
                  <th>Confidence</th>
                </tr>
              </thead>
              <tbody>
                {history.map((item) => (
                  <tr key={item.id}>
                    <td>{item.id}</td>
                    <td>{item.patient_name}</td>
                    <td>{item.payer}</td>
                    <td>{item.cpt_code}</td>
                    <td>{item.scenario}</td>
                    <td>{item.status}</td>
                    <td>{item.confidence_score}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}

      {reviewQueue.length > 0 && (
        <section className="card">
          <h2>Human Review Queue</h2>
          <div className="tableWrap">
            <table>
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Patient</th>
                  <th>Payer</th>
                  <th>CPT</th>
                  <th>Scenario</th>
                  <th>Reason</th>
                </tr>
              </thead>
              <tbody>
                {reviewQueue.map((item) => (
                  <tr key={item.id}>
                    <td>{item.id}</td>
                    <td>{item.patient_name}</td>
                    <td>{item.payer}</td>
                    <td>{item.cpt_code}</td>
                    <td>{item.scenario}</td>
                    <td>{item.review_reason}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}
    </div>
  );
}

export default App;