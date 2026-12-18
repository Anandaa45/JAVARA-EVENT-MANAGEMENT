/* eslint-disable react-refresh/only-export-components */
import { useEffect, useRef } from "react";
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
          Kapasitas {event.capacity ?? 0} peserta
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

export function EventModal({ event, onClose }) {
  const closeRef = useRef(null);
  const triggerRef = useRef(null);
  const onCloseRef = useRef(onClose);

  useEffect(() => {
    onCloseRef.current = onClose;
  }, [onClose]);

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
            <Users size={16} aria-hidden="true" /> Kapasitas {event.capacity ?? 0} peserta
          </span>
        </div>
        <p className="client-modal-desc">{event.description || "Deskripsi event belum tersedia."}</p>
        {/* TODO: aktifkan tombol setelah endpoint pendaftaran peserta tersedia */}
        <button
          type="button"
          className="client-btn client-btn-gold"
          disabled
          aria-disabled="true"
          title="Pendaftaran event segera dibuka"
        >
          Daftar Event <span className="client-soon">Segera Hadir</span>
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
