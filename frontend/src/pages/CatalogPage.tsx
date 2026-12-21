import type { Bootstrap } from "../types";
import { Icon } from "../components/Icon";
import { CourseCard } from "../components/CourseCard";
const approved = [
  ["profissionalizantes", "Profissionalizantes", "briefcase"],
  ["idiomas", "Idiomas", "language"],
  ["preparatorios", "Preparatórios", "book"],
  [
    "analise-de-perfil-comportamental",
    "Análise de Perfil Comportamental",
    "users",
  ],
  ["eja", "EJA", "cap"],
  ["industria", "Indústria", "building"],
];
export function CatalogPage({ data }: { data: Bootstrap }) {
  const query = new URLSearchParams(data.search);
  const category =
    data.path.startsWith("/categoria-curso/") ||
    data.path.startsWith("/product-tag/")
      ? data.path.split("/")[2]
      : query.get("course_category") || "";
  const list = data.catalog!;
  const pages = Math.ceil(list.total / list.limit);
  const categoryRecord = data.categories?.find((v) => v.slug === category);
  const categoryTitle =
    categoryRecord?.slug === "uncategorized"
      ? "Produtos"
      : categoryRecord?.name || "Produtos";
  const categories = approved.flatMap(([slug, name, icon]) => {
    const count = data.categories?.find((v) => v.slug === slug)?.count || 0;
    return count ? [{ slug, name, icon, count }] : [];
  });
  function pageUrl(page: number) {
    const params = new URLSearchParams(data.search);
    params.set("paged", String(page));
    return data.path + "?" + params.toString();
  }
  return (
    <main id="conteudo" className="site-main opportunity-commerce woocommerce">
      <div className="container">
        <nav
          className="woocommerce-breadcrumb"
          aria-label="Navegação estrutural"
        >
          <a href="/">Início</a>
          <span aria-hidden="true">/</span>
          <span>{categoryTitle}</span>
        </nav>
        <header className="woocommerce-products-header">
          <h1 className="woocommerce-products-header__title page-title">
            {categoryTitle}
          </h1>
        </header>
        {!category && categories.length > 0 && (
          <section
            className="course-category-browser"
            aria-labelledby="course-category-browser-title"
          >
            <div className="section-heading">
              <p className="eyebrow">Catálogo</p>
              <h2 id="course-category-browser-title">Categorias de produtos</h2>
            </div>
            <div className="category-grid category-grid--catalog">
              {categories.map(({ slug, name, icon, count }) => (
                <a
                  className="category-card"
                  href={"/categoria-curso/" + slug + "/"}
                  key={slug}
                >
                  <span className="category-card__icon">
                    <Icon name={icon} />
                  </span>
                  <span className="category-card__body">
                    <strong>{name}</strong>
                    <span>
                      {count} {count === 1 ? "produto" : "produtos"}
                    </span>
                  </span>
                  <Icon name="arrow" />
                </a>
              ))}
            </div>
          </section>
        )}
        <form
          className="course-catalog-filters"
          action="/cursos/"
          method="get"
          role="search"
          aria-label="Pesquisar e filtrar produtos"
        >
          <div className="course-catalog-filters__field">
            <label htmlFor="course-search">Buscar produto pelo nome</label>
            <input
              id="course-search"
              name="course_search"
              type="search"
              defaultValue={query.get("course_search") || ""}
              placeholder="Digite o nome do produto"
            />
          </div>
          {categories.length > 0 && (
            <div className="course-catalog-filters__field">
              <label htmlFor="course-category">Categoria</label>
              <select
                id="course-category"
                name="course_category"
                defaultValue={category}
              >
                <option value="">Todas as categorias</option>
                {categories.map(({ slug, name }) => (
                  <option value={slug} key={slug}>
                    {name}
                  </option>
                ))}
              </select>
            </div>
          )}
          <button className="button button--primary" type="submit">
            Pesquisar
          </button>
          {(category || query.get("course_search")) && (
            <a className="button button--ghost" href="/cursos/">
              Limpar filtros
            </a>
          )}
        </form>
        {list.items.length ? (
          <>
            <div className="oe-catalog-toolbar">
              <p className="woocommerce-result-count">
                Mostrando {(list.page - 1) * list.limit + 1}–
                {Math.min(list.page * list.limit, list.total)} de {list.total}{" "}
                resultados
              </p>
              <form className="woocommerce-ordering">
                <label className="screen-reader-text" htmlFor="orderby">
                  Ordenação dos produtos
                </label>
                <select
                  id="orderby"
                  value={query.get("orderby") || "title"}
                  onChange={(e) => {
                    const params = new URLSearchParams(data.search);
                    params.set("orderby", e.target.value);
                    params.delete("paged");
                    location.href = data.path + "?" + params.toString();
                  }}
                >
                  <option value="title">Ordenação por nome</option>
                  <option value="recent">Mais recentes</option>
                  <option value="price">Preço: menor para maior</option>
                  <option value="price-desc">Preço: maior para menor</option>
                </select>
              </form>
            </div>
            <ul className="products columns-3 oe-course-grid">
              {list.items.map((course) => (
                <CourseCard key={course.id} course={course} />
              ))}
            </ul>
            {pages > 1 && (
              <nav
                className="woocommerce-pagination"
                aria-label="Paginação dos produtos"
              >
                <ul>
                  {Array.from({ length: pages }, (_, i) => (
                    <li key={i}>
                      {list.page === i + 1 ? (
                        <span className="current" aria-current="page">
                          {i + 1}
                        </span>
                      ) : (
                        <a href={pageUrl(i + 1)}>{i + 1}</a>
                      )}
                    </li>
                  ))}
                </ul>
              </nav>
            )}
          </>
        ) : (
          <p className="woocommerce-info">
            Nenhum produto foi encontrado para a sua seleção.
          </p>
        )}
      </div>
    </main>
  );
}
