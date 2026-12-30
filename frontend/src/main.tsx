import { createRoot, hydrateRoot } from "react-dom/client";
import { App } from "./App";
import { loadBootstrap } from "./services/bootstrap";
import { applyMetadata } from "./services/seo";
import type { Bootstrap } from "./types";
import "./styles/original.css";
import "./styles/behavior.css";
import "./styles/responsive.css";
import "./styles/professional.css";
import "./styles/designer.css";

declare global {
  interface Window {
    __OPPORTUNITY__?: Bootstrap;
  }
}
const root = document.getElementById("root")!;
if (window.__OPPORTUNITY__) {
  applyMetadata(window.__OPPORTUNITY__, location.origin);
  hydrateRoot(root, <App data={window.__OPPORTUNITY__} />);
} else
  loadBootstrap(location.pathname, location.search)
    .then((data) => {
      applyMetadata(data, location.origin);
      createRoot(root).render(<App data={data} />);
    })
    .catch(() => {
      createRoot(root).render(
        <main className="container section">
          <h1>Opportunity EAD</h1>
          <p role="alert">
            Não foi possível carregar o site. Tente novamente em instantes.
          </p>
          <button className="button" onClick={() => location.reload()}>
            Tentar novamente
          </button>
        </main>,
      );
    });
