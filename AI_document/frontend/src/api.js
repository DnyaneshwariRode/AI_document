// Talks to your FastAPI backend.
// With no VITE_API_URL set, it returns fake data so the UI works on its own.
const API = import.meta.env.VITE_API_URL;

// Turn a failed response into a readable error (FastAPI puts the reason in "detail").
async function fail(res) {
  let detail = `Request failed (${res.status})`;
  try {
    const body = await res.json();
    if (typeof body.detail === "string") detail = body.detail;
  } catch { /* keep the default message */ }
  throw new Error(detail);
}

// POST /upload  ->  { filename, status }
export async function uploadDocument(file) {
  if (!API) return { filename: file.name, status: "saved" };
  const body = new FormData();
  body.append("file", file); // the field must be called "file"
  const res = await fetch(`${API}/upload`, { method: "POST", body });
  if (!res.ok) await fail(res);
  return res.json();
}

// POST /ask  { question }  ->  { answer, sources: [{ filename, page }] }
// Returns { text, source } for the UI, where source is the first cited page.
export async function askQuestion(question) {
  if (!API) {
    await new Promise((r) => setTimeout(r, 700));
    return { text: `Placeholder answer to "${question}". Set VITE_API_URL to use your backend.`, source: null };
  }
  const res = await fetch(`${API}/ask`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question }),
  });
  if (!res.ok) await fail(res);
  const data = await res.json();
  const first = data.sources?.[0];
  return {
    text: data.answer,
    source: first ? { filename: first.filename, page: first.page, quote: first.quote || "" } : null,
  };
}