import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "./AuthContext";
import "./LoginPage.css"; // Reusing styles

const ForgotPassword = () => {
  const navigate = useNavigate();
  const { checkEmailExists, resetPassword } = useAuth();
  const [email, setEmail] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [step, setStep] = useState(1); // 1: email verification, 2: password reset
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const handleEmailSubmit = (e) => {
    e.preventDefault();
    setError("");
    setSuccess("");

    try {
      if (!checkEmailExists(email)) {
        setError("No account found with this email address.");
        return;
      }
      setStep(2);
      setSuccess("Email verified. Please enter your new password.");
    } catch (err) {
      setError(err.message);
    }
  };

  const handlePasswordReset = (e) => {
    e.preventDefault();
    setError("");
    setSuccess("");

    if (newPassword !== confirmPassword) {
      setError("Passwords do not match.");
      return;
    }

    if (newPassword.length < 6) {
      setError("Password must be at least 6 characters long.");
      return;
    }

    try {
      resetPassword(email, newPassword);
      setSuccess("Password reset successfully! You can now login with your new password.");
      setTimeout(() => {
        navigate("/login");
      }, 2000);
    } catch (err) {
      setError(err.message);
    }
  };

  const goBack = () => {
    if (step === 2) {
      setStep(1);
      setNewPassword("");
      setConfirmPassword("");
    } else {
      navigate("/login");
    }
    setError("");
    setSuccess("");
  };

  return (
    <div className="login-container">
      <div className="login-box">
        <h2>{step === 1 ? "Forgot Password" : "Reset Password"}</h2>
        
        {error && <div className="error-message">{error}</div>}
        {success && <div className="success-message">{success}</div>}

        {step === 1 ? (
          <form onSubmit={handleEmailSubmit}>
            <p>Enter your email address and we'll help you reset your password.</p>
            
            <label>Email:</label>
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
              placeholder="Enter your email address"
            />

            <button type="submit" className="login-btn">
              Verify Email
            </button>
          </form>
        ) : (
          <form onSubmit={handlePasswordReset}>
            <p>Enter your new password below.</p>
            
            <label>New Password:</label>
            <input
              type="password"
              value={newPassword}
              onChange={(e) => setNewPassword(e.target.value)}
              required
              placeholder="Enter new password"
              minLength={6}
            />

            <label>Confirm Password:</label>
            <input
              type="password"
              value={confirmPassword}
              onChange={(e) => setConfirmPassword(e.target.value)}
              required
              placeholder="Confirm new password"
              minLength={6}
            />

            <button type="submit" className="login-btn">
              Reset Password
            </button>
          </form>
        )}

        <button onClick={goBack} className="back-btn">
          ← Back to {step === 1 ? "Login" : "Email Verification"}
        </button>
      </div>
    </div>
  );
};

export default ForgotPassword;
