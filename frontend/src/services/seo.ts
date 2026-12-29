import type { Bootstrap } from "../types";
import { plainText } from "./text";

export interface PageMetadata {
  title: string;
  description: string;
  canonical: string;
  noindex: boolean;
  structured?: Record<string, unknown>;
}

export function buildMetadata(data: Bootstrap, origin: string): PageMetadata {
  const base = origin.replace(/\/$/, "");
  const page = data.page;
  const seo = page?.seo || data.course?.seo || {};
  const routeTitles: Record<string, string> = {
    "/contato/": "Contato",
    "/privacidade/": "Política de Privacidade",
    "/politica-de-privacidade/": "Política de Privacidade",
    "/termos/": "Termos de Uso",
    "/termos-de-uso/": "Termos de Uso",
    "/cancelamento-e-reembolso/": "Cancelamento e Reembolso",
    "/certificado/": "Certificado",
    "/login/": "Entrar",
    "/cadastro/": "Criar conta",
    "/minha-conta/": "Minha conta",
    "/nossos-diferenciais/": "Nossos diferenciais",
    "/diferenciais/": "Nossos diferenciais",
    "/seja-representante/": "Seja um representante Opportunity",
    "/seja-um-representante/": "Seja um representante Opportunity",
    "/seja-franqueado/": "Seja um franqueado Opportunity",
    "/seja-um-franqueado/": "Seja um franqueado Opportunity",
    "/seja-master-franqueado/": "Seja um master franqueado Opportunity",
    "/masteres-franqueados/": "Seja um master franqueado Opportunity",
    "/master-franqueado/": "Seja um master franqueado Opportunity",
    "/agendar-atendimento/": "Agendar atendimento",
    "/chamada-de-video/": "Chamada de vídeo",
    "/administracao/": "Administração",
  };
  const title = data.notFound
    ? "Página não encontrada"
    : routeTitles[data.path] ||
      seo._yoast_wpseo_title ||
      seo.rank_math_title ||
      data.course?.title ||
      (data.catalog ? data.archiveTitle || "Produtos" : "") ||
      page?.title ||
      data.archiveTitle ||
      data.bookingEvents?.[0]?.title ||
      (data.bookingManage ? "Agendamento" : "") ||
      (data.searchResults ? "Resultados da busca" : "") ||
      "Opportunity EAD";
  const description =
    seo._yoast_wpseo_metadesc ||
    seo.rank_math_description ||
    plainText(data.course?.excerpt || "").slice(0, 300) ||
    data.site.description;
  const canonicalValue =
    seo._yoast_wpseo_canonical || seo.rank_math_canonical_url;
  const canonical = canonicalValue
    ? new URL(canonicalValue, origin).href
    : base +
      data.path +
      ((data.catalog?.page ||
        (data.archiveTitle && data.searchResults?.page) ||
        1) > 1
        ? "?paged=" + (data.catalog?.page || data.searchResults?.page)
        : "");
  const privatePage = [
    "/login/",
    "/cadastro/",
    "/minha-conta/",
    "/carrinho/",
    "/finalizar-compra/",
    "/administracao/",
  ].includes(data.path);
  const noindex =
    Boolean(data.bookingEvents || data.bookingManage) ||
    data.notFound ||
    privatePage ||
    (Boolean(data.searchResults) && !data.archiveTitle) ||
    new URLSearchParams(data.search).has("course_search");
  const structured = data.course
    ? {
        "@context": "https://schema.org",
        "@type": "Product",
        name: data.course.title,
        description: plainText(data.course.description),
        image: data.course.image
          ? new URL(data.course.image, origin).href
          : undefined,
        sku: data.course.sku || undefined,
        brand: { "@type": "Brand", name: data.site.name },
        url: canonical,
        ...(data.course.price !== null
          ? {
              offers: {
                "@type": "Offer",
                url: canonical,
                price: data.course.price,
                priceCurrency: "BRL",
                availability: data.course.purchasable
                  ? "https://schema.org/InStock"
                  : "https://schema.org/OutOfStock",
              },
            }
          : {}),
      }
    : data.path === "/"
      ? {
          "@context": "https://schema.org",
          "@type": "Organization",
          name: data.site.name,
          url: origin,
          logo: new URL(data.site.logo, origin).href,
        }
      : undefined;
  return { title, description, canonical, noindex, structured };
}

function setMeta(attribute: "name" | "property", key: string, content: string) {
  let element = document.head.querySelector<HTMLMetaElement>(
    `meta[${attribute}="${key}"]`,
  );
  if (!element) {
    element = document.createElement("meta");
    element.setAttribute(attribute, key);
    document.head.appendChild(element);
  }
  element.content = content;
}

export function applyMetadata(data: Bootstrap, origin: string) {
  const metadata = buildMetadata(data, origin);
  document.title = metadata.title + " — " + data.site.name;
  setMeta("name", "description", metadata.description);
  setMeta("name", "robots", metadata.noindex ? "noindex,follow" : "index,follow");
  setMeta("property", "og:title", metadata.title);
  setMeta("property", "og:description", metadata.description);
  setMeta("property", "og:url", metadata.canonical);
  setMeta("property", "og:type", data.course ? "product" : "website");
  let canonical = document.head.querySelector<HTMLLinkElement>(
    'link[rel="canonical"]',
  );
  if (!canonical) {
    canonical = document.createElement("link");
    canonical.rel = "canonical";
    document.head.appendChild(canonical);
  }
  canonical.href = metadata.canonical;
  const existing = document.head.querySelector<HTMLScriptElement>(
    "script[data-opportunity-schema]",
  );
  if (metadata.structured) {
    const script = existing || document.createElement("script");
    script.type = "application/ld+json";
    script.setAttribute("data-opportunity-schema", "true");
    script.textContent = JSON.stringify(metadata.structured).replace(/</g, "\\u003c");
    if (!existing) document.head.appendChild(script);
  } else {
    existing?.remove();
  }
}
