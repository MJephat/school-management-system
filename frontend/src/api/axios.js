import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL,
  headers: {
    "Content-Type": "application/json",
  },
});

// Attach the appropriate token to each request.
api.interceptors.request.use((config) => {
  const accessToken = sessionStorage.getItem("access_token");
  const pendingToken = sessionStorage.getItem("pending_token");

  const token = accessToken || pendingToken;

  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }

  return config;
});

export default api;