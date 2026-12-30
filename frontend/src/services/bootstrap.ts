import { apiBase } from "./api";
import type {
  Bootstrap,
  Site,
  Page,
  Course,
  CourseList,
  Category,
} from "../types";

export async function loadBootstrap(
  path: string,
  search: string,
  base = apiBase,
): Promise<Bootstrap> {
  async function get<T>(route: string): Promise<T> {
    const response = await fetch(base + route, {
      signal: AbortSignal.timeout(20000),
    });
    if (!response.ok)
      throw Object.assign(
        new Error(
          response.status === 404
            ? "Conteúdo não encontrado."
            : "Não foi possível carregar o conteúdo.",
        ),
        { status: response.status },
      );
    return response.json();
  }
  const site = await get<Site>("/site").catch((): Site => ({
    name: "Opportunity EAD", description: "", menu: [], header_layout: "",
    footer_layout: "", public_settings: { whatsapp: "5511938769218", public_email: "contato@opportunityead.com" },
    logo: "/theme/assets/images/logo-opportunity.jpg", privacy_url: "/privacidade/",
    booking_url: "/agendar-atendimento/", login_url: "/login/", source_site: "",
  }));
  const data: Bootstrap = { site, path, search };
  const params = new URLSearchParams(search);
  const taxonomyBases: Record<string, string> = {
    "categoria-curso": "product_cat",
    "product-tag": "product_tag",
    category: "category",
    tag: "post_tag",
  };
  const segment = path.split("/")[1];
  const taxonomy = taxonomyBases[segment];
  try {
    if (params.has("fluent-booking")) {
      if (params.get("fluent-booking") === "booking") data.bookingManage = true;
      else
        data.bookingEvents = await get(
          "/booking/events?host=" +
            encodeURIComponent(params.get("host") || "") +
            "&event=" +
            encodeURIComponent(params.get("event") || ""),
        );
      return data;
    }
    if (params.has("s")) {
      data.searchResults = await get(
        "/search?q=" +
          encodeURIComponent(params.get("s") || "") +
          "&page=" +
          (Number(params.get("paged")) || 1),
      );
      return data;
    }
    if (taxonomy && !/^\/[^/]+\/[^/]+\/$/.test(path)) {
      data.notFound = true;
      return data;
    }
    if (taxonomy === "category" || taxonomy === "post_tag") {
      const archive = await get<
        NonNullable<Bootstrap["searchResults"]> & { title: string }
      >(
        "/archives/" +
          taxonomy +
          "/" +
          encodeURIComponent(path.split("/")[2]) +
          "?page=" +
          Math.max(1, Math.min(10000, Number(params.get("paged")) || 1)),
      );
      data.searchResults = archive;
      data.archiveTitle = archive.title;
      return data;
    }
    if (path.startsWith("/produto/") && !/^\/produto\/[^/]+\/$/.test(path)) {
      data.notFound = true;
      return data;
    }
    if (
      path.startsWith("/categoria-curso/") &&
      !/^\/categoria-curso\/[^/]+\/$/.test(path)
    ) {
      data.notFound = true;
      return data;
    }
    if (path.startsWith("/produto/"))
      data.course = await get<Course>(
        "/courses/" + encodeURIComponent(path.split("/")[2]),
      );
    else if (path === "/administracao/" || path === "/carrinho/" || path === "/finalizar-compra/") return data;
    else if (path === "/produtos/" || path === "/cursos/") { /* catálogo nativo abaixo, sem depender da página do banco */ }
    else if (["/contato/","/privacidade/","/politica-de-privacidade/","/termos/","/termos-de-uso/","/cancelamento-e-reembolso/","/certificado/","/agendar-atendimento/","/chamada-de-video/","/login/","/cadastro/","/minha-conta/","/nossos-diferenciais/","/diferenciais/","/seja-representante/","/seja-um-representante/","/seja-franqueado/","/seja-um-franqueado/","/seja-master-franqueado/","/masteres-franqueados/","/master-franqueado/"].includes(path)) return data;
    else if (!taxonomy)
      data.page = await get<Page>(
        "/pages/resolve?path=" + encodeURIComponent(path),
      );
    if (
      path === "/cursos/" || path === "/produtos/" || taxonomy
    ) {
      const category = taxonomy
        ? path.split("/")[2]
        : params.get("course_category") || params.get("categoria") || "";
      data.categories = await get<Category[]>("/categories");
      if (
        taxonomy &&
        !data.categories.some((v) => v.slug === category && v.kind === taxonomy)
      ) {
        data.notFound = true;
        return data;
      }
      const order = params.get("orderby") || "title";
      const paged = Math.max(
        1,
        Math.min(10000, Number(params.get("paged")) || 1),
      );
      const query = new URLSearchParams({
        search: params.get("course_search") || "",
        category,
        taxonomy: taxonomy || "product_cat",
        page: String(paged),
        limit: "24",
        order: ["title", "recent", "price", "price-desc"].includes(order)
          ? order
          : "title",
      });
      data.catalog = await get<CourseList>("/courses?" + query);
      if (taxonomy)
        data.archiveTitle = data.categories.find(
          (v) => v.slug === category && v.kind === taxonomy,
        )?.name;
      if (paged > 1 && !data.catalog.items.length) data.notFound = true;
    }
    if (data.page?.layout.includes("course-catalog"))
      data.featured = await get<CourseList>("/courses?limit=6&order=recent");
  } catch (error) {
    if ((error as { status?: number }).status === 404) data.notFound = true;
    else throw error;
  }
  return data;
}
