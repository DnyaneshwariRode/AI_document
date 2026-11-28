import { useEffect, useRef, useState } from "react";
import Icon from "./Icon";

export default function Chat({ doc, messages, loading, onAsk, onRegenerate, onShowSource, onAttach }) {
  const [text, setText] = useState("");
  const end = useRef(null);
  const fileInput = useRef(null);

  useEffect(() => { end.current?.scrollIntoView({ behavior: "smooth" }); }, [messages, loading]);

  const submit = (e) => {
    e.preventDefault();
    const q = text.trim();
    if (!q || loading || !doc) return;
    onAsk(q);
    setText("");
  };

  const lastIsAi = messages.length > 0 && messages[messages.length - 1].role === "ai";

  return (
    <section className="pane pane-chat">
      <header className="pane-head">Chat</header>

      <div className="messages" aria-live="polite">
        <div className="msg ai">
          <span className="avatar bot" />
          <div><div className="bubble">{doc ? "How can I help you today?" : "Upload a document and I'll answer questions about it."}</div></div>
        </div>

        {messages.map((m) => (
          <div key={m.id} className={`msg ${m.role}`}>
            {m.role === "ai" && <span className="avatar bot" />}
            <div>
              <div className={`bubble ${m.error ? "error" : ""}`}>{m.text}</div>
              <div className="meta">
                {m.time}
                {m.source?.page && (
                  <button className="link-btn" onClick={() => onShowSource(m.source)}>View on page {m.source.page}</button>
                )}
              </div>
            </div>
            {m.role === "user" && <span className="avatar you" aria-hidden="true">Y</span>}
          </div>
        ))}

        {loading && (
          <div className="msg ai">
            <span className="avatar bot" />
            <div className="bubble typing" aria-label="Thinking"><i /><i /><i /></div>
          </div>
        )}
        <div ref={end} />
      </div>

      {lastIsAi && !loading && (
        <button className="regen" onClick={onRegenerate}><Icon name="refresh" size={16} /> Regenerate</button>
      )}

      <form className="composer" onSubmit={submit}>
        <input ref={fileInput} type="file" hidden multiple accept=".pdf,image/*,.doc,.docx,.txt"
          onChange={(e) => { onAttach(e.target.files); e.target.value = ""; }} />
        <button type="button" className="icon-btn" onClick={() => fileInput.current.click()} aria-label="Add files"><Icon name="image" /></button>
        <input value={text} onChange={(e) => setText(e.target.value)} placeholder={doc ? "Send a message" : "Upload a document first"}
          aria-label="Message" disabled={!doc} />
        <button type="submit" className="icon-btn" disabled={!text.trim() || loading || !doc} aria-label="Send"><Icon name="send" /></button>
        {/* TODO: wire voice input (e.g. the Web Speech API) */}
        <button type="button" className="mic" aria-label="Voice input"><Icon name="mic" /></button>
      </form>
    </section>
  );
}