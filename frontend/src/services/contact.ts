import type { Site } from "../types";

type ContactKind = "default" | "products" | "representative" | "franchisee";

function contactKind(path: string): ContactKind {
  if (path.includes("representante")) return "representative";
  if (path.includes("franqueado")) return "franchisee";
  if (
    path === "/cursos/" ||
    path.startsWith("/produto/") ||
    path.startsWith("/produtos/") ||
    path.startsWith("/categoria-curso/") ||
    path.startsWith("/product-tag/")
  )
    return "products";
  return "default";
}

export function commercialContact(
  site: Site,
  path: string,
  title = "",
  singular = false,
) {
  const settings = site.public_settings;
  const raw = (settings.whatsapp || "").trim();
  const digits = raw.replace(/\D/g, "");
  const base = raw.startsWith("https://")
    ? raw
    : digits
      ? "https://wa.me/" + (digits.length <= 11 ? "55" : "") + digits
      : "/#atendimento";
  const kind = contactKind(path);
  const message =
    settings["whatsapp_message_" + kind] ||
    settings.whatsapp_message_default ||
    (singular && title
      ? 'Olá! Vim da página "' + title + '" e gostaria de atendimento comercial.'
      : kind === "products"
        ? "Olá! Vim da área de produtos da Opportunity EAD e gostaria de atendimento comercial."
        : "Olá! Vim do site Opportunity EAD e gostaria de atendimento comercial.");
  return base.startsWith("https://wa.me/")
    ? base + (base.includes("?") ? "&" : "?") + "text=" + encodeURIComponent(message)
    : base;
}

export function publicPhone(site: Site) {
  const value = site.public_settings.public_phone || site.public_settings.whatsapp || "";
  const digits = value.replace(/\D/g, "");
  if (digits.length === 11)
    return `(${digits.slice(0, 2)}) ${digits.slice(2, 7)}-${digits.slice(7)}`;
  if (digits.length === 10)
    return `(${digits.slice(0, 2)}) ${digits.slice(2, 6)}-${digits.slice(6)}`;
  if (digits.length === 13 && digits.startsWith("55"))
    return `+55 (${digits.slice(2, 4)}) ${digits.slice(4, 9)}-${digits.slice(9)}`;
  return value;
}
