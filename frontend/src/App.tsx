import { ChangeEvent, useState } from "react";

const API_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

const EXAMPLE = `Hi, my name is Karen Whitfield and I am writing about my file.
You can reach me at (204) 555-0143 or karen.whitfield@example.com.
I live at 48 Maple Street, Dauphin, MB R7N 1A1.
My SIN is 046 454 286 and my card number is 4111 1111 1111 1111.`;

const SERVER_ERROR = "Could not reach the server. Check that it is running and try again.";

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

  async function handleFile(event: ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0];
    event.target.value = "";
    if (!file) return;

    updateText("");
    setLoading(true);
    const form = new FormData();
    form.append("file", file);
    try {
      const response = await fetch(`${API_URL}/extract`, { method: "POST", body: form });
      const data = await response.json();
      if (response.ok) setText(data.text);
      else setError(data.detail);
    } catch {
      setError(SERVER_ERROR);
    } finally {
      setLoading(false);
    }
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
      setError(SERVER_ERROR);
    } finally {
      setLoading(false);
    }
  }

  function plainText() {
    return segments.map((s) => (s.label ? `[${s.label}]` : s.text)).join("");
  }

  async function handleCopy() {
    await navigator.clipboard.writeText(plainText());
    setCopied(true);
  }

  function handleDownload() {
    const url = URL.createObjectURL(new Blob([plainText()], { type: "text/plain" }));
    const link = document.createElement("a");
    link.href = url;
    link.download = "redacted.txt";
    link.click();
    URL.revokeObjectURL(url);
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
            <div className="actions">
              <label className="file-button">
                Upload file
                <input type="file" accept=".pdf,.docx,.txt" onChange={handleFile} />
              </label>
              <button className="secondary" onClick={() => updateText(EXAMPLE)}>
                Load example
              </button>
            </div>
          </div>
          <textarea
            aria-label="Original text"
            value={text}
            maxLength={100000}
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
            <div className="actions">
              <button className="secondary" onClick={handleCopy} disabled={!segments.length}>
                {copied ? "Copied" : "Copy text"}
              </button>
              <button className="secondary" onClick={handleDownload} disabled={!segments.length}>
                Download
              </button>
            </div>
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