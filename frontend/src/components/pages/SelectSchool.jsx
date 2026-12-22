import { useState } from "react";
import { useNavigate, Navigate } from "react-router-dom";
import { School, ArrowRight, LogOut } from "lucide-react";
import { useAuth } from "../../context/AuthContext";

export default function SelectSchool() {
  const navigate = useNavigate();

  const {
    user,
    availableSchools,
    pendingToken,
    selectSchool,
    logout,
  } = useAuth();

  const [selectedSchool, setSelectedSchool] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  if (!pendingToken) {
    return <Navigate to="/login" replace />;
  }

  async function handleContinue() {
    if (!selectedSchool) {
      setError("Please select a school.");
      return;
    }

    setLoading(true);
    setError("");

    try {
      await selectSchool(selectedSchool);
      navigate("/dashboard");
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Unable to select this school. Please try again."
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="auth-page">
      <div className="auth-card school-selection-card">
        <div className="auth-brand">
          <div className="auth-logo">
            <School size={27} />
          </div>

          <h1>Select Your School</h1>

          <p>
            Welcome, {user?.first_name}. Choose the school
            you want to access.
          </p>
        </div>

        <div className="school-list">
          {availableSchools.map((item) => (
            <button
              type="button"
              key={item.id}
              className={`school-option ${
                selectedSchool === item.id ? "selected" : ""
              }`}
              onClick={() => {
                setSelectedSchool(item.id);
                setError("");
              }}
            >
              <div className="school-option-icon">
                <School size={22} />
              </div>

              <div className="school-option-details">
                <strong>{item.name}</strong>
                <span>{item.roles.join(", ")}</span>
              </div>

              <div className="school-option-check">
                {selectedSchool === item.id ? "✓" : ""}
              </div>
            </button>
          ))}

          {availableSchools.length === 0 && (
            <p className="auth-error">
              No active schools are available for this account.
            </p>
          )}
        </div>

        {error && (
          <div className="auth-error">
            {error}
          </div>
        )}

        <button
          type="button"
          className="auth-button"
          onClick={handleContinue}
          disabled={loading || !selectedSchool}
        >
          {loading ? "Opening school..." : "Continue"}
          {!loading && <ArrowRight size={18} />}
        </button>

        <button
          type="button"
          className="logout-button"
          onClick={() => {
            logout();
            navigate("/login");
          }}
        >
          <LogOut size={17} />
          Sign out
        </button>
      </div>
    </div>
  );
}