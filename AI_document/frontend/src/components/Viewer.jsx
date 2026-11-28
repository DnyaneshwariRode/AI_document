import { useEffect, useRef, useState } from "react";
import { Document, Page, pdfjs } from "react-pdf";
import "react-pdf/dist/Page/TextLayer.css";
import "react-pdf/dist/Page/AnnotationLayer.css";
import Icon from "./Icon";

pdfjs.GlobalWorkerOptions.workerSrc = new URL("pdfjs-dist/build/pdf.worker.min.mjs", import.meta.url).toString();

export default function Viewer({ doc, highlight }) {
  const [pages, setPages] = useState(0);
  const [page, setPage] = useState(1);
  const [zoom, setZoom] = useState(1);
  const [width, setWidth] = useState(520);
  const box = useRef(null);

  // Fit the page to the pane width
  useEffect(() => {
    if (!box.current) return;
    const ro = new ResizeObserver(([e]) => setWidth(Math.max(240, e.contentRect.width - 64)));
    ro.observe(box.current);
    return () => ro.disconnect();
  }, []);

  // Reset when the document changes, jump when the AI cites a page
  useEffect(() => { setPage(1); setZoom(1); }, [doc?.id]);
  useEffect(() => { if (highlight?.page) setPage(highlight.page); }, [highlight]);

  const quote = (highlight?.quote || "").toLowerCase();
  const markText = ({ str }) =>
    quote && str.trim().length > 3 && quote.includes(str.trim().toLowerCase()) ? `<mark>${str}</mark>` : str;

  const go = (n) => setPage((p) => Math.min(Math.max(1, p + n), pages || 1));

  return (
    <section className="pane">
      <header className="pane-head">{doc ? doc.name : "No document selected"}</header>

      <div className="viewer-scroll" ref={box}>
        {!doc && <p className="empty">Upload a PDF or an image to see it here.</p>}
        {doc?.kind === "pdf" && (
          <Document file={doc.url} onLoadSuccess={({ numPages }) => setPages(numPages)} loading={<p className="empty">Loading…</p>}
            error={<p className="empty">Couldn't open this PDF.</p>}>
            <Page pageNumber={page} width={width * zoom} customTextRenderer={markText} />
          </Document>
        )}
        {doc?.kind === "image" && <img className="doc-image" src={doc.url} alt={doc.name} style={{ width: `${zoom * 100}%` }} />}
        {doc?.kind === "other" && <p className="empty">Preview isn't available for this file type, but you can still ask questions about it.</p>}
      </div>

      {doc && doc.kind !== "other" && (
        <div className="toolbar" role="toolbar" aria-label="Viewer controls">
          <button className="icon-btn" onClick={() => setZoom((z) => Math.max(0.5, +(z - 0.1).toFixed(1)))} aria-label="Zoom out"><Icon name="minus" /></button>
          <span className="tb-label">{Math.round(zoom * 100)}%</span>
          <button className="icon-btn" onClick={() => setZoom((z) => Math.min(2, +(z + 0.1).toFixed(1)))} aria-label="Zoom in"><Icon name="plus" /></button>
          {doc.kind === "pdf" && (
            <>
              <span className="tb-sep" />
              <button className="icon-btn" onClick={() => go(-1)} disabled={page <= 1} aria-label="Previous page"><Icon name="left" /></button>
              <span className="tb-label">{page} / {pages || "–"}</span>
              <button className="icon-btn" onClick={() => go(1)} disabled={page >= pages} aria-label="Next page"><Icon name="right" /></button>
            </>
          )}
        </div>
      )}
    </section>
  );
}