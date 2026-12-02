import {
  ArrowRight,
  CalendarDays,
  Users,
  Sparkles,
  BarChart3,
  Menu,
  X,
  MapPin,
  Leaf,
  MessageSquare
} from "lucide-react";

import { useState } from "react";

const events = [
  {
    title: "Javara Cooking Class",
    category: "Workshop",
    date: "20 Desember 2026",
    location: "Jakarta, Indonesia",
    image:
      "https://images.unsplash.com/photo-1556911220-e15b29be8c8f?w=800",
  },
  {
    title: "Farm to Table Experience",
    category: "Experience",
    date: "25 Desember 2026",
    location: "Bandung, Indonesia",
    image:
      "https://images.unsplash.com/photo-1500382017468-9049fed747ef?w=800",
  },
  {
    title: "Indonesian Food Festival",
    category: "Festival",
    date: "30 Desember 2026",
    location: "Yogyakarta, Indonesia",
    image:
      "https://images.unsplash.com/photo-1555939594-58d7cb561ad1?w=800",
  },
];

function LandingPage() {
  const [menuOpen, setMenuOpen] = useState(false);

  return (
    <div className="landing-page">

      {/* NAVBAR */}
      <nav className="navbar">
        <a href="#" className="brand">
          <span className="brand-icon">
            <Leaf size={25} />
          </span>
          <span>
            <strong>JAVARA</strong>
            <small>INDIGENOUS INDONESIA</small>
          </span>
        </a>

        <button
          className="mobile-menu"
          onClick={() => setMenuOpen(!menuOpen)}
          aria-label="Toggle navigation"
        >
          {menuOpen ? <X /> : <Menu />}
        </button>

        <div className={`nav-links ${menuOpen ? "active" : ""}`}>
          <a href="#home" onClick={() => setMenuOpen(false)}>Home</a>
          <a href="#about" onClick={() => setMenuOpen(false)}>About</a>
          <a href="#events" onClick={() => setMenuOpen(false)}>Events</a>
          <a href="#features" onClick={() => setMenuOpen(false)}>Features</a>
          <a href="#contact" onClick={() => setMenuOpen(false)}>Contact</a>
        </div>

        <div className="nav-actions">
          <a href="/login" className="login-link">Login</a>
          <a href="/login" className="btn-primary nav-button">
            Get Started <ArrowRight size={16} />
          </a>
        </div>
      </nav>

      {/* HERO SECTION */}
      <section className="hero" id="home">
        <div className="hero-content">
          <span className="eyebrow">
            <Sparkles size={15} />
            EVENT MANAGEMENT PLATFORM
          </span>

          <h1>
            Celebrate Culture.
            <br />
            <span>Connect People.</span>
            <br />
            Create Experiences.
          </h1>

          <p>
            Discover meaningful experiences through events,
            culinary traditions, and the richness of Indonesian
            local products with JAVARA.
          </p>

          <div className="hero-actions">
            <a href="#events" className="btn-primary">
              Explore Events <ArrowRight size={18} />
            </a>

            <a href="#about" className="btn-outline">
              Discover JAVARA
            </a>
          </div>

          <div className="hero-statistics">
            <div>
              <strong>24+</strong>
              <span>Events</span>
            </div>
            <div>
              <strong>1.2K+</strong>
              <span>Participants</span>
            </div>
            <div>
              <strong>15+</strong>
              <span>Collaborations</span>
            </div>
          </div>
        </div>

        <div className="hero-visual">
          <img
            src="https://images.unsplash.com/photo-1547592180-85f173990554?w=1000"
            alt="Indonesian culinary experience"
          />

          <div className="floating-card">
            <div className="floating-icon">
              <CalendarDays size={22} />
            </div>
            <div>
              <strong>Discover Experiences</strong>
              <span>Explore upcoming JAVARA events</span>
            </div>
          </div>

          <div className="hero-decoration"></div>
        </div>
      </section>

      {/* ABOUT */}
      <section className="about-section" id="about">
        <div className="section-label">ABOUT JAVARA</div>

        <div className="about-content">
          <h2>
            Bringing Indonesia's
            <span> Local Heritage </span>
            to the World.
          </h2>

          <p>
            JAVARA celebrates the diversity of Indonesian
            food culture, local ingredients, and traditional
            knowledge through meaningful experiences and
            community collaboration.
          </p>
        </div>

        <div className="about-values">
          <div>
            <Leaf />
            <h3>Local Heritage</h3>
            <p>Preserving Indonesian culinary traditions.</p>
          </div>

          <div>
            <Users />
            <h3>Community</h3>
            <p>Connecting people through experiences.</p>
          </div>

          <div>
            <Sparkles />
            <h3>Innovation</h3>
            <p>Combining culture with modern technology.</p>
          </div>
        </div>
      </section>

      {/* EVENTS */}
      <section className="events-section" id="events">
        <div className="section-heading">
          <div>
            <div className="section-label">DISCOVER EXPERIENCES</div>
            <h2>Upcoming Events</h2>
            <p>Find experiences worth remembering.</p>
          </div>

          <a href="/login" className="view-all">
            Manage Events <ArrowRight size={17} />
          </a>
        </div>

        <div className="event-grid">
          {events.map((event, index) => (
            <article className="event-card" key={index}>
              <div className="event-image">
                <img src={event.image} alt={event.title} />
                <span className="event-category">
                  {event.category}
                </span>
              </div>

              <div className="event-info">
                <h3>{event.title}</h3>

                <div className="event-detail">
                  <CalendarDays size={15} />
                  {event.date}
                </div>

                <div className="event-detail">
                  <MapPin size={15} />
                  {event.location}
                </div>

                <a href="/login" className="event-link">
                  Discover Event <ArrowRight size={16} />
                </a>
              </div>
            </article>
          ))}
        </div>
      </section>

      {/* FEATURES */}
      <section className="features-section" id="features">
        <div className="section-label">OUR PLATFORM</div>

        <h2>
          Everything You Need.
          <span> One Platform.</span>
        </h2>

        <p className="features-description">
          An integrated platform designed to manage events
          and create smarter promotional content.
        </p>

        <div className="features-grid">
          <div className="feature-card">
            <CalendarDays />
            <h3>Event Management</h3>
            <p>
              Organize events, manage information,
              and monitor event activities.
            </p>
          </div>

          <div className="feature-card">
            <Users />
            <h3>Participant Management</h3>
            <p>
              Manage registrations and attendance
              in one integrated system.
            </p>
          </div>

          <div className="feature-card">
            <Sparkles />
            <h3>AI Content Studio</h3>
            <p>
              Generate promotional captions and
              creative images with AI.
            </p>
          </div>

          <div className="feature-card">
            <BarChart3 />
            <h3>Analytics Dashboard</h3>
            <p>
              Monitor event performance through
              informative data visualization.
            </p>
          </div>
        </div>
      </section>

      {/* CTA */}
      <section className="cta-section">
        <div>
          <span>READY TO GET STARTED?</span>
          <h2>Create Meaningful Experiences with JAVARA.</h2>
          <p>
            Manage events, connect communities,
            and create promotional content more easily.
          </p>
        </div>

        <a href="/login" className="btn-light">
          Access Dashboard <ArrowRight size={18} />
        </a>
      </section>

      {/* FOOTER */}
      <footer className="footer" id="contact">
        <div className="footer-brand">
          <h2>JAVARA</h2>
          <p>INDIGENOUS INDONESIA</p>
          <span>
            Celebrating local heritage through
            innovation and meaningful experiences.
          </span>
        </div>

        <div className="footer-links">
          <h4>Explore</h4>
          <a href="#home">Home</a>
          <a href="#about">About</a>
          <a href="#events">Events</a>
          <a href="#features">Features</a>
        </div>

        <div className="footer-links">
          <h4>Platform</h4>
          <a href="/login">Admin Login</a>
          <a href="/login">Dashboard</a>
        </div>

        <div className="footer-social">
          <h4>Connect With Us</h4>
          <a href="https://www.instagram.com/" target="_blank" rel="noreferrer">
            <MessageSquare size={20} /> Instagram
          </a>
          <span>Indonesia</span>
        </div>

        <div className="footer-bottom">
          © 2026 JAVARA Event Management. All Rights Reserved.
        </div>
      </footer>

    </div>
  );
}

export default LandingPage;