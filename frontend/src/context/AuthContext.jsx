import { createContext, useContext, useState,} from "react";

import api from "../api/axios";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    const stored = sessionStorage.getItem("user");
    return stored ? JSON.parse(stored) : null;
  });

  const [school, setSchool] = useState(() => {
    const stored = sessionStorage.getItem("school");
    return stored ? JSON.parse(stored) : null;
  });

  const [availableSchools, setAvailableSchools] = useState(() => {
    const stored = sessionStorage.getItem("available_schools");
    return stored ? JSON.parse(stored) : [];
  });

  const [accessToken, setAccessToken] = useState(
    () => sessionStorage.getItem("access_token")
  );

  const [pendingToken, setPendingToken] = useState(
    () => sessionStorage.getItem("pending_token")
  );

  async function login(email, password) {
    const response = await api.post("/auth/login", {
      email,
      password,
    });

    const data = response.data;

    sessionStorage.setItem("pending_token", data.access_token);
    sessionStorage.setItem("user", JSON.stringify(data.user));
    sessionStorage.setItem(
      "available_schools",
      JSON.stringify(data.available_schools)
    );

    sessionStorage.removeItem("access_token");
    sessionStorage.removeItem("school");

    setPendingToken(data.access_token);
    setAccessToken(null);
    setUser(data.user);
    setSchool(null);
    setAvailableSchools(data.available_schools);

    return data;
  }

  async function selectSchool(schoolId) {
    const response = await api.post("/auth/select-school", {
      school_id: schoolId,
    });

    const data = response.data;

    sessionStorage.setItem("access_token", data.access_token);
    sessionStorage.setItem("user", JSON.stringify(data.user));
    sessionStorage.setItem("school", JSON.stringify(data.school));

    sessionStorage.removeItem("pending_token");
    sessionStorage.removeItem("available_schools");

    setAccessToken(data.access_token);
    setPendingToken(null);
    setUser(data.user);
    setSchool(data.school);
    setAvailableSchools([]);

    return data;
  }

  function logout() {
    sessionStorage.clear();

    setUser(null);
    setSchool(null);
    setAvailableSchools([]);
    setAccessToken(null);
    setPendingToken(null);
  }

  const value = {
    user,
    school,
    availableSchools,
    accessToken,
    pendingToken,
    login,
    selectSchool,
    logout,
  };

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);

  if (!context) {
    throw new Error("useAuth must be used inside AuthProvider");
  }

  return context;
}