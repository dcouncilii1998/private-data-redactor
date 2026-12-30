import { useState } from "react";

const API_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

const EXAMPLE = `Hi, my name is Karen Whitfield and I am writing about my file.
You can reach me at (204) 555-0143 or karen.whitfield@example.com.
I live at 48 Maple Street, Dauphin, MB R7N 1A1.
My SIN is 046 454 286 and my card number is 4111 1111 1111 1111.`;

type Segment = { text: string; label: string | null };

export default function App() {
  const [text, setText] = useState("");
  const [segments, setSegments] = useState<Segment[]>([]);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [copied, setCopied] = useState(false);

  function updateText(value: string) {
    setText(value);
    setSegments([]);
    setError("");
  }

  async function handleRedact() {
    setLoading(true);
    setError("");
    setCopied(false);
    try {
      const response = await fetch(`${API_URL}/redact`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text }),
      });
      if (!response.ok) throw new Error();
      const data = await response.json();
      setSegments(data.segments);
    } catch {
      setError("Could not reach the server. Check that it is running and try again.");
    } finally {
      setLoading(false);
    }
  }

  async function handleCopy() {
    const plain = segments.map((s) => (s.label ? `[${s.label}]` : s.text)).join("");
    await navigator.clipboard.writeText(plain);
    setCopied(true);
  }

  const count = segments.filter((s) => s.label).length;

  return (
    <main>
      <h1>Private Data Redactor</h1>
      <p className="intro">Black out personal details before you share a document.</p>

      <div className="panels">
        <section className="panel">
          <div className="panel-header">
            <h2>Original</h2>
            <button className="secondary" onClick={() => updateText(EXAMPLE)}>
              Load example
            </button>
          </div>
          <textarea
            aria-label="Original text"
            value={text}
            maxLength={20000}
            placeholder="Paste your text here"
            onChange={(e) => updateText(e.target.value)}
          />
          <button onClick={handleRedact} disabled={!text.trim() || loading}>
            {loading ? "Working..." : "Redact"}
          </button>
        </section>

        <section className="panel">
          <div className="panel-header">
            <h2>Redacted</h2>
            <button className="secondary" onClick={handleCopy} disabled={!segments.length}>
              {copied ? "Copied" : "Copy text"}
            </button>
          </div>
          <div className="output">
            {segments.length === 0 && <span className="muted">Results will show here.</span>}
            {segments.map((s, i) =>
              s.label ? (
                <mark key={i}>{s.label}</mark>
              ) : (
                <span key={i}>{s.text}</span>
              ),
            )}
          </div>
          {segments.length > 0 && <p className="muted">Items redacted: {count}</p>}
        </section>
      </div>

      {error && <p className="error" role="alert">{error}</p>}
      <p className="muted">Automatic detection can miss things. Read the result before sharing it.</p>
    </main>
  );
}