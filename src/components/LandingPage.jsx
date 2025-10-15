import React from "react";
import { useNavigate } from "react-router-dom";
import "./LandingPage.css";

const LandingPage = () => {
  const navigate = useNavigate();

  return (
    <div>
      {/* Navigation Bar */}
      <nav className="navbar">
        <div className="navbar-left">
          <span className="website-name">Convention Hall</span>
        </div>
        <div className="navbar-right">
          <button onClick={() => navigate("/login")} className="nav-btn">
            Login
          </button>
          <button onClick={() => navigate("/signup")} className="nav-btn">
            Signup
          </button>
        </div>
      </nav>

      {/* Landing Content */}
      <div className="landing-container">
        <div className="overlay">
          <h1 className="welcome-text">Welcome to Convention Hall</h1>
          <p className="tagline">
            The perfect venue for your events, meetings, and celebrations.
          </p>
          <button
            className="cta-btn"
            onClick={() => navigate("/signup")}
          >
            Book Now
          </button>
        </div>
      </div>

      {/* Features Section */}
      <section className="features-section">
        <h2>Why Choose Us?</h2>
        <div className="features-list">
          <div className="feature-item">
            <h3>Spacious Halls</h3>
            <p>Accommodate large gatherings with modern amenities.</p>
          </div>
          <div className="feature-item">
            <h3>Prime Location</h3>
            <p>Easy access and ample parking for your guests.</p>
          </div>
          <div className="feature-item">
            <h3>Custom Packages</h3>
            <p>Tailored solutions for weddings, conferences, and more.</p>
          </div>
        </div>
      </section>
    </div>
  );
};

export default LandingPage;