/* eslint-disable react-refresh/only-export-components */
import { useEffect, useRef, useState } from "react";
import { CalendarDays, MapPin, Users, X } from "lucide-react";

const STATUS_LABEL = {
  draft: "Draft",
  planning: "Akan Datang",
  published: "Pendaftaran Dibuka",
  completed: "Selesai",
};

const FOCUSABLE =
  'button:not([disabled]), [href], input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])';

export const formatDate = (value) => {
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return "Tanggal belum tersedia";
  return date.toLocaleDateString("id-ID", { day: "numeric", month: "long", year: "numeric" });
};

export const getBadge = (status) => STATUS_LABEL[status] || "Akan Datang";

export const isUpcoming = (event) => {
  const time = new Date(event.event_date).getTime();
  return !Number.isNaN(time) && time >= Date.now();
};

export const getInitials = (name = "") =>
  name
    .trim()
    .split(/\s+/)
    .slice(0, 2)
    .map((part) => part[0]?.toUpperCase() || "")
    .join("") || "J";

export function EventCard({ event, onDetail, heading: Heading = "h3" }) {
  return (
    <article className="client-event-card">
      <div className="client-event-top">
        <span className="client-event-date">
          <CalendarDays size={15} aria-hidden="true" />
          {formatDate(event.event_date)}
        </span>
        <span className={`client-status client-status-${event.status}`}>{getBadge(event.status)}</span>
      </div>
      <Heading>{event.name}</Heading>
      <div className="client-event-meta">
        <span>
          <MapPin size={15} aria-hidden="true" />
          {event.location || "Lokasi belum ditentukan"}
        </span>
        <span>
          <Users size={15} aria-hidden="true" />
          {event.capacity > 0 ? `${event.participant_count ?? 0} / ${event.capacity} peserta` : "Tanpa batas kuota"}
        </span>
      </div>
      <button type="button" className="client-card-action" onClick={() => onDetail(event)}>
        Lihat Detail
      </button>
    </article>
  );
}

export function EventRow({ event, onDetail }) {
  return (
    <li>
      <button type="button" className="client-event-row" onClick={() => onDetail(event)}>
        <span className="client-event-row-date">{formatDate(event.event_date)}</span>
        <span className="client-event-row-name">{event.name}</span>
        <span className="client-event-row-loc">{event.location || "Lokasi belum ditentukan"}</span>
      </button>
    </li>
  );
}

export function EventModal({ event, onClose, onRegister, onRecommend, isRegistered = false }) {
  const closeRef = useRef(null);
  const triggerRef = useRef(null);
  const onCloseRef = useRef(onClose);
  const [registering, setRegistering] = useState(false);
  const [registrationError, setRegistrationError] = useState("");
  const [recommendationResult, setRecommendationResult] = useState(null);

  useEffect(() => {
    onCloseRef.current = onClose;
  }, [onClose]);

  useEffect(() => {
    if (!event || !onRecommend) return undefined;
    let active = true;
    onRecommend(event)
      .then((items) => { if (active) setRecommendationResult({ eventId: event.id, items }); })
      .catch((error) => { if (active) setRecommendationResult({ eventId: event.id, error: error.message }); });
    return () => { active = false; };
  }, [event, onRecommend]);

  const hasRecommendationResult = Boolean(event && recommendationResult && String(recommendationResult.eventId) === String(event.id));
  const recommendations = hasRecommendationResult ? recommendationResult.items || [] : [];
  const recommendationError = hasRecommendationResult ? recommendationResult.error : "";
  const recommendationsLoading = Boolean(event && onRecommend && !hasRecommendationResult);

  useEffect(() => {
    if (!event) return undefined;
    triggerRef.current = document.activeElement;
    closeRef.current?.focus();

    const handleKeyDown = (e) => {
      if (e.key === "Escape") {
        e.preventDefault();
        onCloseRef.current();
        return;
      }
      if (e.key !== "Tab") return;
      const modal = closeRef.current?.closest(".client-modal");
      if (!modal) return;
      const items = Array.from(modal.querySelectorAll(FOCUSABLE));
      if (!items.length) return;
      const first = items[0];
      const last = items[items.length - 1];
      const active = document.activeElement;
      if (e.shiftKey && (active === first || !modal.contains(active))) {
        e.preventDefault();
        last.focus();
      } else if (!e.shiftKey && (active === last || !modal.contains(active))) {
        e.preventDefault();
        first.focus();
      }
    };

    document.addEventListener("keydown", handleKeyDown);
    return () => {
      document.removeEventListener("keydown", handleKeyDown);
      const trigger = triggerRef.current;
      if (trigger instanceof HTMLElement && document.contains(trigger)) trigger.focus();
    };
  }, [event]);

  if (!event) return null;

  return (
    <div className="client-modal-backdrop" onClick={onClose}>
      <div
        className="client-modal"
        role="dialog"
        aria-modal="true"
        aria-labelledby="client-event-modal-title"
        onClick={(e) => e.stopPropagation()}
      >
        <button
          type="button"
          ref={closeRef}
          className="client-modal-close"
          onClick={onClose}
          aria-label="Tutup detail event"
        >
          <X size={18} aria-hidden="true" />
        </button>
        <span className={`client-status client-status-${event.status}`}>{getBadge(event.status)}</span>
        <h2 id="client-event-modal-title">{event.name}</h2>
        <div className="client-modal-meta">
          <span>
            <CalendarDays size={16} aria-hidden="true" /> {formatDate(event.event_date)}
          </span>
          <span>
            <MapPin size={16} aria-hidden="true" /> {event.location || "Lokasi belum ditentukan"}
          </span>
          <span>
            <Users size={16} aria-hidden="true" /> {event.capacity > 0 ? `${event.participant_count ?? 0} / ${event.capacity} peserta` : "Tanpa batas kuota"}
          </span>
        </div>
        <p className="client-modal-desc">{event.description || "Deskripsi event belum tersedia."}</p>
        <section className="client-product-recommendations" aria-live="polite">
          <h3>Rekomendasi Produk</h3>
          {recommendationsLoading ? <p>Mencari produk yang cocok...</p> : recommendationError ? <p>{recommendationError}</p> : recommendations.length ? (
            <ul>{recommendations.map((product) => <li key={product.product_id}><strong>{product.name}</strong><span>{product.category}</span></li>)}</ul>
          ) : <p>Belum ada rekomendasi untuk event ini.</p>}
        </section>
        {registrationError && <p className="client-registration-error" role="alert">{registrationError}</p>}
        <button
          type="button"
          className="client-btn client-btn-gold"
          disabled={registering || isRegistered || event.status !== "published" || !isUpcoming(event) || (Number(event.capacity) > 0 && Number(event.participant_count) >= Number(event.capacity))}
          onClick={async () => {
            setRegistrationError("");
            setRegistering(true);
            try { await onRegister(event.id); }
            catch (error) { setRegistrationError(error.message); }
            finally { setRegistering(false); }
          }}
        >
          {registering ? "Mendaftarkan..." : isRegistered ? "Sudah Terdaftar" : Number(event.capacity) > 0 && Number(event.participant_count) >= Number(event.capacity) ? "Kuota Penuh" : event.status !== "published" || !isUpcoming(event) ? "Pendaftaran Ditutup" : "Daftar Event"}
        </button>
      </div>
    </div>
  );
}

export function EmptyState({ icon: Icon, title, description, action, heading: Heading = "h3" }) {
  return (
    <div className="client-empty">
      <span className="client-empty-icon">
        <Icon size={24} aria-hidden="true" />
      </span>
      <Heading>{title}</Heading>
      <p>{description}</p>
      {action}
    </div>
  );
}
