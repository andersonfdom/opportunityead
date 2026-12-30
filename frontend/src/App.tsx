import type { Bootstrap } from "./types";
import { Header, SourceLayout, PageContext } from "./components/SourceLayout";
import { CatalogPage } from "./pages/CatalogPage";
import { CoursePage } from "./pages/CoursePage";
import { CartPage } from "./pages/CartPage";
import { CheckoutPage } from "./pages/CheckoutPage";
import { AccountPage } from "./pages/AccountPage";
import { AdminPage } from "./pages/AdminPage";
import { Icon } from "./components/Icon";
import { ContentCard } from "./components/ContentCard";
import { BookingPage } from "./pages/BookingPage";
import { TrustPage, SiteFooter, TRUST_PATHS } from "./pages/TrustPage";
import { ClientCorrections } from "./components/ClientCorrections";
import { SchedulingPage } from "./pages/SchedulingPage";
import { InfoPage, INFO_PATHS } from "./pages/InfoPage";

export function App({ data }: { data: Bootstrap }) {
  let body;
  if (data.path === "/agendar-atendimento/") body = <SchedulingPage site={data.site} kind="scheduling_request" />;
  else if (data.path === "/chamada-de-video/") body = <SchedulingPage site={data.site} kind="video_call" />;
  else if (INFO_PATHS.includes(data.path))
    body = <InfoPage path={data.path} site={data.site} />;
  else if (["/login/", "/cadastro/", "/minha-conta/"].includes(data.path))
    body = (
      <AccountPage
        initialMode={data.path === "/cadastro/" ? "register" : "login"}
      />
    );
  else if (TRUST_PATHS.includes(data.path))
    body = <TrustPage path={data.path} site={data.site} />;
  else if (data.notFound)
    body = (
      <main id="conteudo" className="site-main not-found">
        <div className="container container--narrow not-found__inner">
          <div className="not-found__icon">
            <Icon name="book" />
          </div>
          <p className="eyebrow">404</p>
          <h1>Esta página não foi encontrada</h1>
          <p>
            O endereço pode ter mudado. Use a busca ou volte para a página
            inicial.
          </p>
          <form role="search" method="get" className="search-form" action="/">
            <label>
              Pesquisar por:
              <input type="search" name="s" placeholder="Pesquisar…" />
            </label>
            <button className="button" type="submit">
              Pesquisar
            </button>
          </form>
          <a className="button button--primary" href="/">
            Voltar ao início
          </a>
        </div>
      </main>
    );
  else if (data.path === "/carrinho/") body = <CartPage />;
  else if (data.path === "/finalizar-compra/") body = <CheckoutPage site={data.site} />;
  else if ((data.path === "/produtos/" || data.path === "/cursos/") && data.catalog) body = <CatalogPage data={data} />;
  else if (data.bookingEvents || data.bookingManage)
    body = <BookingPage events={data.bookingEvents} search={data.search} />;
  else if (data.searchResults || data.page?.kind === "post") {
    const list = data.searchResults;
    const page = data.page;
    const items =
      list?.items ||
      (page
        ? [
            {
              id: page.legacy_id,
              title: page.title,
              path: page.path,
              content: page.content,
              published_at: page.seo.published_at,
            },
          ]
        : []);
    body = (
      <main id="conteudo" className="site-main page-main">
        <header className="page-hero">
          <div className="container">
            <p className="eyebrow">Conteúdos</p>
            <h1>Aprenda com a Opportunity EAD</h1>
          </div>
        </header>
        <div className="container section-space">
          {items.length ? (
            <div className="content-grid">
              {items.map((item) => (
                <ContentCard key={item.path} item={item} />
              ))}
            </div>
          ) : (
            <div className="empty-state">
              <Icon name="book" />
              <h2>Nenhum conteúdo publicado ainda</h2>
              <p>Novos materiais aparecerão aqui assim que forem publicados.</p>
            </div>
          )}
          {list && list.total > list.limit && (
            <nav aria-label="Paginação dos conteúdos">
              {Array.from(
                { length: Math.ceil(list.total / list.limit) },
                (_, i) => (
                  <a
                    className="button button--ghost"
                    key={i}
                    href={
                      data.archiveTitle
                        ? data.path + "?paged=" + (i + 1)
                        : "/?s=" +
                          encodeURIComponent(
                            new URLSearchParams(data.search).get("s") || "",
                          ) +
                          "&paged=" +
                          (i + 1)
                    }
                    aria-current={i + 1 === list.page ? "page" : undefined}
                  >
                    {i + 1}
                  </a>
                ),
              )}
            </nav>
          )}
        </div>
      </main>
    );
  } else if (data.path === "/administracao/") body = <AdminPage />;
  else if (data.course) body = <CoursePage course={data.course} />;
  else if (data.catalog) body = <CatalogPage data={data} />;
  else if (data.page?.template === "cart") body = <CartPage />;
  else if (data.page?.template === "checkout")
    body = <CheckoutPage site={data.site} />;
  else if (data.page?.template === "account") body = <AccountPage />;
  else if (data.page?.layout)
    body = (
      <SourceLayout
        html={data.page.layout}
        site={data.site}
        featured={data.featured}
      />
    );
  else
    body = (
      <main id="conteudo" className="site-main page-main">
        <header className="page-hero">
          <div className="container container--narrow">
            <p className="eyebrow">Opportunity EAD</p>
            <h1>{data.page?.title}</h1>
          </div>
        </header>
        <div className="container container--narrow entry-content">
          <SourceLayout html={data.page?.content || ""} site={data.site} />
        </div>
      </main>
    );
  return (
    <PageContext.Provider
      value={{
        path: data.path,
        title: data.page?.title || data.course?.title || "",
        singular:
          Boolean(data.page || data.course) && !data.notFound && !data.catalog,
      }}
    >
      <Header site={data.site} /><ClientCorrections path={data.path} />
      {body}
      <SiteFooter site={data.site} />
    </PageContext.Provider>
  );
}
