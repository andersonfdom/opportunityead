import type { Site } from "../types";
type ContactKind = "default" | "products" | "representative" | "franchisee";
function contactKind(path: string): ContactKind {
  if (path.includes("representante")) return "representative";
  if (path.includes("franqueado")) return "franchisee";
  if (path === "/cursos/" || path.startsWith("/produto/") || path.startsWith("/produtos/") || path.startsWith("/categoria-curso/") || path.startsWith("/product-tag/")) return "products";
  return "default";
}
export function commercialContact(site: Site, path: string, title = "", singular = false) {
  const settings = site.public_settings;
  const kind = contactKind(path);
  const message =
    settings["whatsapp_message_" + kind] ||
    (kind === "default"
      ? "Olá! Quero falar com uma pessoa da equipe Opportunity, pode me ajudar?"
      : singular && title
        ? 'Olá! Vim da página "' + title + '" e gostaria de atendimento comercial.'
        : kind === "products"
          ? "Olá! Vim da área de produtos da Opportunity EAD e gostaria de conhecer os pacotes disponíveis."
          : "Olá! Vim do site Opportunity EAD e gostaria de atendimento comercial.");
  return "https://wa.me/5511938769218?text=" + encodeURIComponent(message);
}
export function publicPhone(_site: Site) { return "(11) 93876-9218"; }
