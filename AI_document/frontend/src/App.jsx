// import { useState } from 'react'
// import heroImg from './assets/hero.png'
// import reactLogo from './assets/react.svg'
// import viteLogo from './assets/vite.svg'
// import './App.css'

// function App() {
//   const [count, setCount] = useState(0)

//   return (
//     <>
//       <section id="center">
//         <div className="hero">
//           <img src={heroImg} className="base" width="170" height="179" alt="" />
//           <img src={reactLogo} className="framework" alt="React logo" />
//           <img src={viteLogo} className="vite" alt="Vite logo" />
//         </div>
//         <div>
//           <h1>Get started</h1>
//           <p>
//             Edit <code>src/App.jsx</code> and save to test <code>HMR</code>
//           </p>
//         </div>
//         <button
//           type="button"
//           className="counter"
//           onClick={() => setCount((count) => count + 1)}
//         >
//           Count is {count}
//         </button>
//       </section>

//       <div className="ticks"></div>

//       <section id="next-steps">
//         <div id="docs">
//           <svg className="icon" role="presentation" aria-hidden="true">
//             <use href="/icons.svg#documentation-icon"></use>
//           </svg>
//           <h2>Documentation</h2>
//           <p>Your questions, answered</p>
//           <ul>
//             <li>
//               <a href="https://vite.dev/" target="_blank">
//                 <img className="logo" src={viteLogo} alt="" />
//                 Explore Vite
//               </a>
//             </li>
//             <li>
//               <a href="https://react.dev/" target="_blank">
//                 <img className="button-icon" src={reactLogo} alt="" />
//                 Learn more
//               </a>
//             </li>
//           </ul>
//         </div>
//         <div id="social">
//           <svg className="icon" role="presentation" aria-hidden="true">
//             <use href="/icons.svg#social-icon"></use>
//           </svg>
//           <h2>Connect with us</h2>
//           <p>Join the Vite community</p>
//           <ul>
//             <li>
//               <a href="https://github.com/vitejs/vite" target="_blank">
//                 <svg
//                   className="button-icon"
//                   role="presentation"
//                   aria-hidden="true"
//                 >
//                   <use href="/icons.svg#github-icon"></use>
//                 </svg>
//                 GitHub
//               </a>
//             </li>
//             <li>
//               <a href="https://chat.vite.dev/" target="_blank">
//                 <svg
//                   className="button-icon"
//                   role="presentation"
//                   aria-hidden="true"
//                 >
//                   <use href="/icons.svg#discord-icon"></use>
//                 </svg>
//                 Discord
//               </a>
//             </li>
//             <li>
//               <a href="https://x.com/vite_js" target="_blank">
//                 <svg
//                   className="button-icon"
//                   role="presentation"
//                   aria-hidden="true"
//                 >
//                   <use href="/icons.svg#x-icon"></use>
//                 </svg>
//                 X.com
//               </a>
//             </li>
//             <li>
//               <a href="https://bsky.app/profile/vite.dev" target="_blank">
//                 <svg
//                   className="button-icon"
//                   role="presentation"
//                   aria-hidden="true"
//                 >
//                   <use href="/icons.svg#bluesky-icon"></use>
//                 </svg>
//                 Bluesky
//               </a>
//             </li>
//           </ul>
//         </div>
//       </section>

//       <div className="ticks"></div>
//       <section id="spacer"></section>
//     </>
//   )
// }

// export default App








// import { useRef, useState } from "react";
// import "./App.css";
// import Sidebar from "./components/Sidebar";
// import Viewer from "./components/Viewer";
// import Chat from "./components/Chat";
// import { askQuestion } from "./api";

// const now = () => new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
// const today = () => new Date().toLocaleDateString("en-GB", { day: "2-digit", month: "short", year: "numeric" });
// const kindOf = (f) => (f.type === "application/pdf" ? "pdf" : f.type.startsWith("image/") ? "image" : "other");

// export default function App() {
//   const [docs, setDocs] = useState([]);
//   const [activeId, setActiveId] = useState(null);
//   const [chats, setChats] = useState({}); // { [docId]: message[] }
//   const [history, setHistory] = useState([]);
//   const [loading, setLoading] = useState(false);
//   const [highlight, setHighlight] = useState(null);
//   const [collapsed, setCollapsed] = useState(false);
//   const picker = useRef(null);

//   const doc = docs.find((d) => d.id === activeId) || null;
//   const messages = chats[activeId] || [];

//   const addFiles = (fileList) => {
//     const added = [...fileList].map((file) => ({
//       id: crypto.randomUUID(), file, name: file.name, kind: kindOf(file), url: URL.createObjectURL(file), date: today(),
//     }));
//     if (!added.length) return;
//     setDocs((d) => [...added, ...d]);
//     setActiveId(added[0].id);
//     setHighlight(null);
//     // To index files on your backend, call uploadDocument(file) from "./api" here.
//   };

//   const push = (docId, msg) => setChats((c) => ({ ...c, [docId]: [...(c[docId] || []), msg] }));

//   const ask = async (question, { replaceLast = false } = {}) => {
//     if (!doc) return;
//     const id = doc.id;
//     if (!replaceLast) {
//       push(id, { id: crypto.randomUUID(), role: "user", text: question, time: now() });
//       setHistory((h) => [{ id: crypto.randomUUID(), q: question, docId: id }, ...h]);
//     } else {
//       setChats((c) => ({ ...c, [id]: c[id].slice(0, -1) })); // drop the old AI answer
//     }
//     setLoading(true);
//     try {
//       const res = await askQuestion(id, question, doc.file);
//       push(id, { id: crypto.randomUUID(), role: "ai", text: res.text, source: res.source, time: now() });
//       if (res.source) setHighlight(res.source);
//     } catch (err) {
//       push(id, { id: crypto.randomUUID(), role: "ai", error: true, time: now(),
//         text: `Something went wrong: ${err.message}. Check your connection and try again.` });
//     } finally {
//       setLoading(false);
//     }
//   };

//   const regenerate = () => {
//     const lastUser = [...messages].reverse().find((m) => m.role === "user");
//     if (lastUser) ask(lastUser.text, { replaceLast: true });
//   };

//   return (
//     <div className={`app ${collapsed ? "side-collapsed" : ""}`}>
//       <input ref={picker} type="file" hidden multiple accept=".pdf,image/*,.doc,.docx,.txt"
//         onChange={(e) => { addFiles(e.target.files); e.target.value = ""; }} />

//       <Sidebar docs={docs} activeId={activeId} history={history} collapsed={collapsed}
//         onToggle={() => setCollapsed((c) => !c)} onSelect={(id) => { setActiveId(id); setHighlight(null); }}
//         onNew={() => picker.current.click()}
//         onPickHistory={(h) => { setActiveId(h.docId); setHighlight(null); }} />

//       <div className="main">
//         <header className="topbar">
//           <label className="doc-select">
//             <span className="sr-only">Active document</span>
//             <select value={activeId || ""} onChange={(e) => setActiveId(e.target.value)} disabled={!docs.length}>
//               {!docs.length && <option value="">No documents</option>}
//               {docs.map((d) => <option key={d.id} value={d.id}>{d.name}</option>)}
//             </select>
//           </label>
//           <div className="user"><span className="avatar you" aria-hidden="true">Y</span> You</div>
//         </header>

//         <div className="panes">
//           <Viewer doc={doc} highlight={highlight} />
//           <Chat doc={doc} messages={messages} loading={loading} onAsk={ask} onRegenerate={regenerate}
//             onShowSource={setHighlight} onAttach={addFiles} />
//         </div>
//       </div>
//     </div>
//   );
// }





import { useRef, useState } from "react";
import "./App.css";
import Sidebar from "./components/Sidebar";
import Viewer from "./components/Viewer";
import Chat from "./components/Chat";
import { askQuestion, uploadDocument } from "./api";

const now = () => new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
const today = () => new Date().toLocaleDateString("en-GB", { day: "2-digit", month: "short", year: "numeric" });
const kindOf = (f) => (f.type === "application/pdf" ? "pdf" : f.type.startsWith("image/") ? "image" : "other");

export default function App() {
  const [docs, setDocs] = useState([]);
  const [activeId, setActiveId] = useState(null);
  const [chats, setChats] = useState({}); // { [docId]: message[] }
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(false);
  const [highlight, setHighlight] = useState(null);
  const [collapsed, setCollapsed] = useState(false);
  const picker = useRef(null);

  const doc = docs.find((d) => d.id === activeId) || null;
  const messages = chats[activeId] || [];

  const addFiles = (fileList) => {
    const added = [...fileList].map((file) => ({
      id: crypto.randomUUID(), file, name: file.name, kind: kindOf(file), url: URL.createObjectURL(file),
      date: today(), status: "uploading", error: "",
    }));
    if (!added.length) return;
    setDocs((d) => [...added, ...d]);
    setActiveId(added[0].id);
    setHighlight(null);

    // Send each file to the backend and mark it ready or failed
    const update = (id, patch) => setDocs((d) => d.map((x) => (x.id === id ? { ...x, ...patch } : x)));
    added.forEach(async (d) => {
      try {
        await uploadDocument(d.file);
        update(d.id, { status: "ready" });
      } catch (err) {
        update(d.id, { status: "error", error: err.message });
      }
    });
  };

  // Jump to the document and page the answer came from
  const showSource = (s) => {
    const match = docs.find((d) => d.name === s.filename);
    if (match) setActiveId(match.id);
    setHighlight(s);
  };

  const push = (docId, msg) => setChats((c) => ({ ...c, [docId]: [...(c[docId] || []), msg] }));

  const ask = async (question, { replaceLast = false } = {}) => {
    if (!doc) return;
    const id = doc.id;
    if (!replaceLast) {
      push(id, { id: crypto.randomUUID(), role: "user", text: question, time: now() });
      setHistory((h) => [{ id: crypto.randomUUID(), q: question, docId: id }, ...h]);
    } else {
      setChats((c) => ({ ...c, [id]: c[id].slice(0, -1) })); // drop the old AI answer
    }
    setLoading(true);
    try {
      const res = await askQuestion(question);
      push(id, { id: crypto.randomUUID(), role: "ai", text: res.text, source: res.source, time: now() });
      if (res.source) showSource(res.source);
    } catch (err) {
      push(id, { id: crypto.randomUUID(), role: "ai", error: true, time: now(),
        text: `Something went wrong: ${err.message}. Check your connection and try again.` });
    } finally {
      setLoading(false);
    }
  };

  const regenerate = () => {
    const lastUser = [...messages].reverse().find((m) => m.role === "user");
    if (lastUser) ask(lastUser.text, { replaceLast: true });
  };

  return (
    <div className={`app ${collapsed ? "side-collapsed" : ""}`}>
      <input ref={picker} type="file" hidden multiple accept=".pdf,image/*,.doc,.docx,.txt"
        onChange={(e) => { addFiles(e.target.files); e.target.value = ""; }} />

      <Sidebar docs={docs} activeId={activeId} history={history} collapsed={collapsed}
        onToggle={() => setCollapsed((c) => !c)} onSelect={(id) => { setActiveId(id); setHighlight(null); }}
        onNew={() => picker.current.click()}
        onPickHistory={(h) => { setActiveId(h.docId); setHighlight(null); }} />

      <div className="main">
        <header className="topbar">
          <label className="doc-select">
            <span className="sr-only">Active document</span>
            <select value={activeId || ""} onChange={(e) => setActiveId(e.target.value)} disabled={!docs.length}>
              {!docs.length && <option value="">No documents</option>}
              {docs.map((d) => <option key={d.id} value={d.id}>{d.name}</option>)}
            </select>
          </label>
          <div className="user"><span className="avatar you" aria-hidden="true">Y</span> You</div>
        </header>

        <div className="panes">
          <Viewer doc={doc} highlight={highlight} />
          <Chat doc={doc} messages={messages} loading={loading} onAsk={ask} onRegenerate={regenerate}
            onShowSource={showSource} onAttach={addFiles} />
        </div>
      </div>
    </div>
  );
}