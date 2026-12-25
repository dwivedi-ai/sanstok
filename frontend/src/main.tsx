import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import "./styles/fonts.css";
import "./styles/tokens.css";
import "./styles/base.css";
import { App } from "./App";

// After the program was updated, a page that is still open asks for files that are gone: load it anew, but only once.
window.addEventListener("vite:preloadError", e => {
  if (sessionStorage.getItem("sanstok.reloaded") === location.pathname) return;
  sessionStorage.setItem("sanstok.reloaded", location.pathname);
  e.preventDefault();
  location.reload();
});
createRoot(document.getElementById("app")!).render(<StrictMode><App /></StrictMode>);
