import { useEffect, useState } from "react";
import { Download, Sparkles } from "lucide-react";
import ModuleSidebar from "./ModuleSidebar.jsx";
import "./ModulePage.css";
import "./AIContentPage.css";
import { API_BASE_URL as API } from "../lib/api.js";

const emptyEvent = { event_name: "", description: "", event_date: "", event_time: "", location: "" };
const emptyDraft = { title: "", content: "", content_type: "social_caption", status: "draft" };
const authHeaders = () => ({ Authorization: `Bearer ${localStorage.getItem("javara_token") || ""}` });

async function request(path, options = {}) {
  const response = await fetch(`${API}${path}`, {
    ...options,
    headers: { "Content-Type": "application/json", ...authHeaders(), ...options.headers },
  });
  const payload = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(payload.error?.message || payload.message || "Permintaan gagal.");
  return payload;
}

export default function AIContentPage() {
  const [mode, setMode] = useState("caption");
  const [event, setEvent] = useState(emptyEvent);
  const [style, setStyle] = useState("auto");
  const [theme, setTheme] = useState("auto");
  const [caption, setCaption] = useState("");
  const [poster, setPoster] = useState(null);
  const [items, setItems] = useState([]);
  const [draft, setDraft] = useState(emptyDraft);
  const [editingId, setEditingId] = useState(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  const load = () => request("/api/ai-content", { headers: {} }).then((payload) => setItems(payload.data || []));
  useEffect(() => { load().catch((reason) => setError(reason.message)); }, []);

  const updateEvent = (key) => (e) => setEvent((current) => ({ ...current, [key]: e.target.value }));
  const generate = async (e) => {
    e.preventDefault();
    setBusy(true);
    setError("");
    setMessage("");
    setCaption("");
    setPoster(null);
    const body = Object.fromEntries(Object.entries(event).filter(([, value]) => value.trim()));
    try {
      const payload = await request(`/api/ai-content/generate/${mode}`, {
        method: "POST",
        body: JSON.stringify({ ...body, [mode === "caption" ? "style" : "theme"]: mode === "caption" ? style : theme }),
      });
      if (mode === "caption") setCaption(payload.data.caption);
      else setPoster(payload.data);
    } catch (reason) {
      setError(reason.message);
    } finally {
      setBusy(false);
    }
  };

  const saveCaption = async () => {
    setBusy(true);
    setError("");
    setMessage("");
    try {
      await request("/api/ai-content", {
        method: "POST",
        body: JSON.stringify({ title: event.event_name, content: caption, content_type: "social_caption", status: "draft" }),
      });
      setMessage("Caption tersimpan sebagai draft.");
      await load();
    } catch (reason) {
      setError(reason.message);
    } finally {
      setBusy(false);
    }
  };

  const saveDraft = async (e) => {
    e.preventDefault();
    setBusy(true);
    setError("");
    setMessage("");
    try {
      await request(`/api/ai-content${editingId ? `/${editingId}` : ""}`, {
        method: editingId ? "PUT" : "POST",
        body: JSON.stringify(draft),
      });
      setDraft(emptyDraft);
      setEditingId(null);
      setMessage("Draft tersimpan.");
      await load();
    } catch (reason) {
      setError(reason.message);
    } finally {
      setBusy(false);
    }
  };

  const remove = async (id) => {
    if (!window.confirm("Hapus draft ini?")) return;
    try {
      await request(`/api/ai-content/${id}`, { method: "DELETE" });
      await load();
    } catch (reason) {
      setError(reason.message);
    }
  };

  return (
    <div className="module-page">
      <ModuleSidebar />
      <div className="module-main">
        <main className="module-content">
          <div className="module-heading">
            <div><h1>AI Content Studio</h1><p>Generate caption promosi dan poster event berbasis AI.</p></div>
            <span className="module-demo">AI GENERATED · REVIEW BEFORE PUBLISH</span>
          </div>

          <section className="module-card">
            <div className="ai-mode-tabs" role="tablist" aria-label="Jenis konten AI">
              <button type="button" role="tab" aria-selected={mode === "caption"} className={mode === "caption" ? "active" : ""} onClick={() => { setMode("caption"); setCaption(""); setPoster(null); setError(""); }}>Caption</button>
              <button type="button" role="tab" aria-selected={mode === "poster"} className={mode === "poster" ? "active" : ""} onClick={() => { setMode("poster"); setCaption(""); setPoster(null); setError(""); }}>Poster</button>
              <button type="button" role="tab" aria-selected={mode === "draft"} className={mode === "draft" ? "active" : ""} onClick={() => { setMode("draft"); setCaption(""); setPoster(null); setError(""); }}>Draft Manual</button>
            </div>
            {mode === "draft" ? <form className="ai-generation-form" onSubmit={saveDraft}>
              <label>Judul<input className="module-input" value={draft.title} onChange={(e) => setDraft({ ...draft, title: e.target.value })} maxLength={180} /></label>
              <div className="ai-event-details"><label>Jenis konten<select className="module-select" value={draft.content_type} onChange={(e) => setDraft({ ...draft, content_type: e.target.value })}><option value="social_caption">Social caption</option><option value="email">Email</option><option value="short_copy">Short copy</option></select></label><label>Status<select className="module-select" value={draft.status} onChange={(e) => setDraft({ ...draft, status: e.target.value })}><option value="draft">Draft</option><option value="review">Review</option><option value="published">Published</option></select></label></div>
              <label>Konten<textarea className="module-input" value={draft.content} onChange={(e) => setDraft({ ...draft, content: e.target.value })} rows={8} minLength={3} required /></label>
              <div className="ai-draft-actions"><button className="module-button" disabled={busy}>{editingId ? "Simpan Perubahan" : "Simpan Draft"}</button>{editingId && <button type="button" className="module-button secondary" onClick={() => { setDraft(emptyDraft); setEditingId(null); }}>Batal</button>}</div>
            </form> : <form className="ai-generation-form" onSubmit={generate}>
              <label>Nama event<input className="module-input" value={event.event_name} onChange={updateEvent("event_name")} minLength={1} maxLength={200} required /></label>
              <label>Deskripsi event<textarea className="module-input" value={event.description} onChange={updateEvent("description")} maxLength={3000} rows={4} required /></label>
              <div className="ai-event-details">
                <label>Tanggal<input className="module-input" type="date" value={event.event_date} onChange={updateEvent("event_date")} /></label>
                <label>Waktu<input className="module-input" type="time" value={event.event_time} onChange={updateEvent("event_time")} /></label>
                <label>Lokasi<input className="module-input" value={event.location} onChange={updateEvent("location")} maxLength={300} /></label>
              </div>
              {mode === "caption" ? (
                <label>Gaya caption<select className="module-select" value={style} onChange={(e) => setStyle(e.target.value)}><option value="auto">Pilih otomatis</option><option value="cultural_storytelling">Cultural storytelling</option><option value="curated_experience">Curated experience</option><option value="informative_announcement">Informative announcement</option></select></label>
              ) : (
                <label>Tema poster<select className="module-select" value={theme} onChange={(e) => setTheme(e.target.value)}><option value="auto">Pilih otomatis</option><option value="heritage_beige">Heritage beige</option><option value="forest_harvest">Forest harvest</option><option value="golden_heritage">Golden heritage</option><option value="tropical_culture">Tropical culture</option></select></label>
              )}
              <button className="module-button ai-generate-button" disabled={busy}><Sparkles size={15} />{busy ? "Sedang membuat…" : `Generate ${mode === "caption" ? "Caption" : "Poster"}`}</button>
            </form>}
          </section>

          {error && <p className="ai-feedback error" role="alert">{error}</p>}
          {message && <p className="ai-feedback success" role="status">{message}</p>}

          {caption && <section className="module-card ai-result-card"><h2>Hasil Caption</h2><textarea className="module-input" value={caption} onChange={(e) => setCaption(e.target.value)} rows={8} /><button className="module-button" onClick={saveCaption} disabled={busy}>Simpan sebagai Draft</button></section>}

          {poster && <section className="module-card ai-result-card"><h2>Hasil Poster · {poster.width} × {poster.height}</h2><img className="ai-poster-preview" src={`data:${poster.mime_type};base64,${poster.image_base64}`} alt={`Poster ${event.event_name}`} /><a className="module-button ai-download-button" href={`data:${poster.mime_type};base64,${poster.image_base64}`} download={`${event.event_name.trim().replace(/[^a-z0-9]+/gi, "-").toLowerCase() || "javara-poster"}.png`}><Download size={15} />Unduh Poster PNG</a></section>}

          <section className="module-card ai-history-card"><h2>Konten Tersimpan</h2>{items.length ? items.map((item) => <article className="module-content-item" key={item.id}><strong>{item.title || "Untitled draft"}</strong><span>{item.content_type} · {item.status}</span><p>{item.content}</p><button className="module-action" onClick={() => { setDraft({ title: item.title || "", content: item.content || "", content_type: item.content_type || "social_caption", status: item.status || "draft" }); setEditingId(item.id); setMode("draft"); window.scrollTo({ top: 0, behavior: "smooth" }); }}>Edit</button><button className="module-action danger" onClick={() => remove(item.id)}>Hapus</button></article>) : <div className="module-empty">Belum ada konten tersimpan.</div>}</section>
        </main>
      </div>
    </div>
  );
}
