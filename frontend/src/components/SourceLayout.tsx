import { createContext, useContext, useEffect, useRef, useState } from "react";
import parse, { Element, domToReact } from "html-react-parser";
import type { Site, CourseList } from "../types";
import { LeadForm } from "./LeadForm";
import { MasterMap } from "./MasterMap";
import { Testimonials } from "./Testimonials";
import { CourseCard } from "./CourseCard";
import { Icon } from "./Icon";
import { api } from "../services/api";
import { commercialContact, publicPhone } from "../services/contact";
import { NativeForm } from "./NativeForm";
export const PageContext = createContext({
  path: "/",
  title: "",
  singular: false,
});

function PlanButton({ id, label }: { id: number; label: string }) {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  return (
    <>
      <button
        className="button button--primary"
        type="button"
        disabled={busy}
        onClick={async () => {
          setBusy(true);
          try {
            await api("/cart/items", {
              method: "PUT",
              body: JSON.stringify({ course_id: id, quantity: 1 }),
            });
            location.href = "/finalizar-compra/";
          } catch (e) {
            setError((e as Error).message);
            setBusy(false);
          }
        }}
      >
        {label}
      </button>
      {error && <p role="alert">{error}</p>}
    </>
  );
}

const primaryMenuLabels: Record<string, string> = {
  "/institucional/": "Institucional",
  "/cursos/": "Produtos",
  "/diferenciais/": "Nossos diferenciais",
  "/seja-um-representante/": "Seja um representante Opportunity",
  "/seja-um-franqueado/": "Seja um franqueado Opportunity",
  "/masteres-franqueados/": "Seja um master franqueado Opportunity",
};
const primaryMenuOrder = Object.keys(primaryMenuLabels);

function Navigation({ site, location }: { site: Site; location: string }) {
  const context = useContext(PageContext);
  const [open, setOpen] = useState<number | null>(null);
  const aliases: Record<string, string> = {
    "/produtos/": "/cursos/",
    "/nossos-diferenciais/": "/nossos-diferenciais/",
    "/diferenciais/": "/nossos-diferenciais/",
    "/seja-um-representante/": "/seja-representante/",
    "/seja-um-franqueado/": "/seja-franqueado/",
    "/masteres-franqueados/": "/seja-master-franqueado/",
    "/login/": "/login/",
  };
  const menu = site.menu.map((item) => {
    const url = aliases[item.url] || item.url;
    const label =
      location === "primary" && !item.parent
        ? primaryMenuLabels[url]
        : undefined;
    return {
      ...item,
      url,
      label: label ?? (url === "/cursos/" ? "Produtos" : item.label),
    };
  });
  const items = menu.filter((v) => !v.parent);
  if (location === "primary") {
    const order = (url: string) => {
      const index = primaryMenuOrder.indexOf(url);
      return index === -1 ? primaryMenuOrder.length : index;
    };
    items.sort((a, b) => order(a.url) - order(b.url));
  }
  const active = (url: string) =>
    url === "/cursos/"
      ? context.path === "/cursos/" ||
        context.path.startsWith("/produto/") ||
        context.path.startsWith("/categoria-curso/") ||
        context.path.startsWith("/product-tag/")
      : url === "/"
        ? context.path === "/"
        : context.path === url || context.path.startsWith(url);
  return (
    <ul className="primary-menu">
      {items.map((item) => {
        const children =
          location === "footer"
            ? []
            : menu.filter((v) => v.parent === item.id);
        const current = active(item.url);
        return (
          <li
            key={item.id}
            className={
              "menu-item" +
              (children.length ? " menu-item-has-children" : "") +
              (current ? " current-menu-item" : "")
            }
          >
            <a href={item.url} aria-current={current ? "page" : undefined}>
              {item.label}
            </a>
            {children.length > 0 && (
              <>
                <button
                  className="submenu-toggle"
                  type="button"
                  aria-label={
                    (open === item.id ? "Fechar" : "Abrir") +
                    " submenu de " +
                    item.label
                  }
                  aria-expanded={open === item.id}
                  aria-controls={"submenu-" + item.id}
                  onClick={() => setOpen(open === item.id ? null : item.id)}
                >
                  <Icon name="chevron-right" />
                </button>
                <ul
                  className="sub-menu"
                  id={"submenu-" + item.id}
                  data-expanded={open === item.id}
                >
                  {children.map((child) => (
                    <li
                      className={
                        "menu-item" + (active(child.url) ? " current-menu-item" : "")
                      }
                      key={child.id}
                    >
                      <a
                        href={child.url}
                        aria-current={active(child.url) ? "page" : undefined}
                      >
                        {child.label}
                      </a>
                    </li>
                  ))}
                </ul>
              </>
            )}
          </li>
        );
      })}
      {location === "primary" && (
        <li
          className={
            "menu-item menu-item--cart" +
            (context.path === "/carrinho/" ? " current-menu-item" : "")
          }
        >
          <a
            href="/carrinho/"
            aria-current={context.path === "/carrinho/" ? "page" : undefined}
          >
            Carrinho
          </a>
        </li>
      )}
    </ul>
  );
}

function FeaturedCourses({
  initial,
  site,
}: {
  initial?: CourseList;
  site: Site;
}) {
  const context = useContext(PageContext);
  const [data, setData] = useState<CourseList | undefined>(initial);
  const [error, setError] = useState("");
  useEffect(() => {
    if (!initial)
      api<CourseList>("/courses?limit=6&order=recent")
        .then(setData)
        .catch((e) => setError(e.message));
  }, [initial]);
  return (
    <div className="course-catalog">
      <div className="course-catalog__heading">
        <div>
          <p className="eyebrow">Catálogo</p>
          <h3>Produtos em destaque</h3>
        </div>
        <a className="text-link" href="/produtos/">
          Ver todos os produtos
          <Icon name="arrow" />
        </a>
      </div>
      {error ? (
        <p role="alert">{error}</p>
      ) : data?.items.length ? (
        <div className="course-grid">
          {data.items.map((course) => (
            <CourseCard key={course.id} course={course} featured />
          ))}
        </div>
      ) : data ? (
        <div className="empty-state empty-state--compact">
          <Icon name="book" />
          <h4>Nosso catálogo está sendo preparado</h4>
          <p>
            Fale com nossa equipe para conhecer as opções disponíveis enquanto
            os produtos são publicados aqui.
          </p>
          <a
            href={commercialContact(
              site,
              context.path,
              context.title,
              context.singular,
            )}
            className="button button--primary"
          >
            Consultar opções
          </a>
        </div>
      ) : (
        <p role="status">Carregando produtos…</p>
      )}
    </div>
  );
}

export function SourceLayout({
  html,
  site,
  featured,
}: {
  html: string;
  site: Site;
  featured?: CourseList;
}) {
  const context = useContext(PageContext);
  const settings = site.public_settings;
  const attr = (value: string) =>
    value
      .replaceAll("&", "&amp;")
      .replaceAll('"', "&quot;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;");
  const contact = commercialContact(
    site,
    context.path,
    context.title,
    context.singular,
  );
  const phone = publicPhone(site);
  const rendered = html
    .replace(/<p>\s*(\[fluentform\s+id=["']?\d+["']?\s*\])\s*<\/p>/g, '$1')
    .replace(
      /\[fluentform\s+id=["']?(\d+)["']?\s*\]/g,
      '<oe-native-form data-id="$1"></oe-native-form>',
    )
    .replaceAll("https://oe-contact.invalid", attr(contact))
    .replaceAll(
      "https://oe-booking.invalid",
      attr(site.booking_url || "/#agendamento"),
    )
    .replaceAll(
      'href="/minha-conta/"',
      'href="' + attr(site.login_url || "/minha-conta/") + '"',
    )
    .replaceAll("/theme/assets/images/logo-opportunity.jpg", attr(site.logo))
    .replace(/Ver cursos/gi, "Ver produtos")
    .replaceAll('href="/diferenciais/"', 'href="/nossos-diferenciais/"')
    .replaceAll('href="/seja-um-representante/"', 'href="/seja-representante/"')
    .replaceAll('href="/seja-um-franqueado/"', 'href="/seja-franqueado/"')
    .replaceAll('href="/masteres-franqueados/"', 'href="/seja-master-franqueado/"');
  return (
    <>
      {parse(rendered, {
        replace(node) {
          if (!(node instanceof Element)) return;
          if (node.name === "oe-native-form")
            return <NativeForm id={Number(node.attribs["data-id"])} />;
          if (node.name === "oe-form") {
            try {
              return (
                <LeadForm
                  config={JSON.parse(node.attribs["data-props"])}
                  site={site}
                />
              );
            } catch {
              return (
                <p role="alert">Não foi possível carregar este formulário.</p>
              );
            }
          }
          if (node.name === "oe-navigation")
            return (
              <Navigation
                site={site}
                location={node.attribs["data-location"]}
              />
            );
          if (node.name === "oe-testimonials")
            return <Testimonials settings={settings} />;
          if (node.attribs.class === "contact-list")
            return (
              <ul className="contact-list">
                <li>
                  <Icon name="building" />
                  <span>
                    {settings.address ||
                      "Rua Leonardo de Fassio, 97, Jardim Santa Helena, São Paulo/SP, CEP 04.785-020"}
                  </span>
                </li>
                {phone && (
                  <li>
                    <Icon name="whatsapp" />
                    <a href={contact}>{phone}</a>
                  </li>
                )}
                {settings.public_email && (
                  <li>
                    <Icon name="book" />
                    <a href={"mailto:" + settings.public_email}>
                      {settings.public_email}
                    </a>
                  </li>
                )}
              </ul>
            );
          if (
            html.includes("<footer") &&
            node.name === "a" &&
            node.attribs.class === "button button--outline-light" &&
            (settings.instagram_url || settings.facebook_url)
          )
            return (
              <>
                <a className={node.attribs.class} href={contact}>
                  {domToReact(
                    node.children as Parameters<typeof domToReact>[0],
                  )}
                </a>
                <ul className="social-links" aria-label="Redes sociais">
                  {[
                    ["instagram_url", "Instagram"],
                    ["facebook_url", "Facebook"],
                  ].map(([key, label]) =>
                    settings[key] ? (
                      <li key={key}>
                        <a
                          href={settings[key]}
                          target="_blank"
                          rel="noopener noreferrer"
                        >
                          {label}{" "}
                          <span className="screen-reader-text">
                            (abre em nova janela)
                          </span>
                        </a>
                      </li>
                    ) : null,
                  )}
                </ul>
              </>
            );
          if (
            node.name === "article" &&
            node.attribs.class === "study-mode-card"
          ) {
            const heading = node.children.find(
              (v) => v instanceof Element && v.name === "h3",
            );
            const title =
              heading instanceof Element
                ? heading.children
                    .map((v) => ("data" in v ? v.data : ""))
                    .join("")
                : "";
            const slug = {
              "Opportunity Você": "voce",
              "Opportunity Família": "familia",
              "Opportunity EJA - Educação de Jovens e Adultos": "eja",
            }[title];
            const id = slug
              ? Number(settings["checkout_" + slug + "_product_id"] || 0)
              : 0;
            if (slug && !id)
              return (
                <article className="study-mode-card">
                  {domToReact(
                    node.children as Parameters<typeof domToReact>[0],
                    {
                      replace(child) {
                        if (child instanceof Element && child.name === "button")
                          return (
                            <a
                              className="button button--primary"
                              href={
                                "https://wa.me/5511938769218?text=" +
                                encodeURIComponent(
                                  "Olá! Quero esse plano (" + title + ") e falar com a equipe para concluir minha matrícula.",
                                )
                              }
                              target="_blank"
                              rel="noopener noreferrer"
                            >
                              Quero esse — falar com a equipe
                            </a>
                          );
                        if (
                          child instanceof Element &&
                          child.attribs.class === "study-mode-card__note"
                        )
                          return (
                            <p className="study-mode-card__note">
                              Matrícula assistida pela equipe no WhatsApp ou
                              pelo e-mail contato@opportunityead.com, com
                              orientação do próximo passo após o pagamento.
                            </p>
                          );
                      },
                    },
                  )}
                </article>
              );
            if (id)
              return (
                <article className="study-mode-card">
                  {domToReact(
                    node.children as Parameters<typeof domToReact>[0],
                    {
                      replace(child) {
                        if (child instanceof Element && child.name === "button")
                          return <PlanButton id={id} label="Quero esse" />;
                        if (
                          child instanceof Element &&
                          child.attribs.class === "study-mode-card__note"
                        )
                          return <></>;
                      },
                    },
                  )}
                </article>
              );
          }
          if (node.attribs.class === "site-footer__bottom")
            return (
              <div className="site-footer__bottom">
                <div className="container site-footer__bottom-inner">
                  <p>
                    © {new Date().getFullYear()} OPPORTUNITY
                    PROFISSIONALIZANTE EAD. Todos os direitos reservados.
                  </p>
                  <p className="site-footer__legal">
                    DPR SERVICOS EMPRESARIAIS LTDA · CNPJ
                    50.964.835/0001-30 · Rua Leonardo de Fassio, 97, Jardim
                    Santa Helena, São Paulo/SP, CEP 04.785-020 · WhatsApp
                    (11) 93876-9218 · contato@opportunityead.com
                  </p>
                  <nav aria-label="Informações legais">
                    <a href="/contato/">Contato</a>{" "}
                    <a href={site.privacy_url}>Política de Privacidade</a>{" "}
                    <a href="/termos/">Termos de Uso</a>{" "}
                    <a href="/cancelamento-e-reembolso/">
                      Cancelamento e Reembolso
                    </a>{" "}
                    <a href="/certificado/">Certificado</a>
                  </nav>
                </div>
              </div>
            );
          if (node.attribs.class === "course-catalog")
            return <FeaturedCourses initial={featured} site={site} />;
          if (node.attribs.class?.split(" ").includes("master-map"))
            return <MasterMap />;
        },
      })}
    </>
  );
}

export function Header({ site }: { site: Site }) {
  const context = useContext(PageContext);
  const [open, setOpen] = useState(false);
  useEffect(() => {
    const query = matchMedia("(min-width:80rem)");
    const close = () => setOpen(false);
    query.addEventListener("change", close);
    return () => query.removeEventListener("change", close);
  }, []);
  const links: [string, string][] = [
    ["/institucional/", "Institucional"],
    ["/produtos/", "Produtos"],
    ["/seja-representante/", "Representante"],
    ["/seja-franqueado/", "Franqueado"],
    ["/seja-master-franqueado/", "Master franqueado"],
    ["/nossos-diferenciais/", "Diferenciais"],
    ["/carrinho/", "Carrinho"],
  ];
  const current = (url: string) =>
    url === "/produtos/"
      ? context.path === url || context.path === "/cursos/" || context.path.startsWith("/produto/") || context.path.startsWith("/categoria-curso/")
      : context.path === url;
  const nav = (
    <ul className="oe-nav__list">
      {links.map(([url, label]) => (
        <li key={url}>
          <a href={url} aria-current={current(url) ? "page" : undefined} onClick={() => setOpen(false)}>
            {label}
          </a>
        </li>
      ))}
    </ul>
  );
  const actions = (
    <>
      <a className="button button--contact" href="https://wa.me/5511938769218" target="_blank" rel="noopener noreferrer">
        Fale Conosco
      </a>
      <a className="button button--primary" href="/login/">Faça seu login</a>
    </>
  );
  return (
    <header className="oe-header">
      <div className="container oe-header__inner">
        <a className="oe-brand" href="/" aria-label="Opportunity EAD — início">
          {site.logo && <img className="oe-brand__logo" src={site.logo} alt="" width="54" height="54" />}
          <span className="oe-brand__text">
            <span className="oe-brand__name">OPPORTUNITY EAD</span>
            <span className="oe-brand__tagline">Conhecimento que transforma!</span>
          </span>
        </a>
        <nav className="oe-nav" aria-label="Menu principal">{nav}</nav>
        <div className="oe-header__actions">{actions}</div>
        <button className="oe-menu-button" type="button" aria-expanded={open}
          aria-controls="oe-mobile-menu" onClick={() => setOpen(!open)}>
          {open ? "Fechar ✕" : "Menu ☰"}
        </button>
      </div>
      <div className="oe-mobile-panel" id="oe-mobile-menu" data-open={open}>
        <div className="container">
          <nav aria-label="Menu principal móvel">{nav}</nav>
          <div className="oe-mobile-panel__actions">{actions}</div>
        </div>
      </div>
    </header>
  );
}
