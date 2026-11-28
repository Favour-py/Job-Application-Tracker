const LOCAL_API_URL = "http://localhost:8000";
const DEPLOYED_API_URL = "https://job-application-tracker-backend-bsz8.onrender.com";

export const API_URL =
    import.meta.env.VITE_API_URL
    || (typeof window !== "undefined" && window.location.hostname === "localhost"
        ? LOCAL_API_URL
        : DEPLOYED_API_URL);
