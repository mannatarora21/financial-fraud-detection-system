import axios from "axios";

export const client = axios.create({
  baseURL: import.meta.env.VITE_API_URL || "",
  timeout: 10000,
});

// "npm run build:demo" makes the online demo, which has no server.
if (import.meta.env.MODE === "demo")
  client.defaults.adapter = async (config) =>
    (await import("./demo/server")).default(config);
