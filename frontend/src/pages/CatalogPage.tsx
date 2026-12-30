import type { Bootstrap } from "../types";
import { Icon } from "../components/Icon";
import { CourseCard } from "../components/CourseCard";
const modalities = [
  ["profissionalizantes", "Profissionalizantes", "briefcase", "Formações práticas para desenvolver habilidades profissionais e ampliar oportunidades no mercado de trabalho."],
  ["idiomas", "Idiomas", "language", "Cursos para desenvolver comunicação em outro idioma, com estudo flexível e acompanhamento da equipe."],
  ["industria", "Indústria", "building", "Formações voltadas às rotinas, à segurança e às competências exigidas no ambiente industrial."],
  ["preparatorios", "Preparatórios", "book", "Preparação objetiva para provas e processos seletivos, com organização de estudos e foco no resultado."],
  ["eja", "EJA", "cap", "Educação de Jovens e Adultos para retomar os estudos com flexibilidade e acompanhamento."],
  ["analise-de-perfil-comportamental", "Análise de Perfil Comportamental", "users", "Avaliação para compreender comportamentos, potencialidades e caminhos de desenvolvimento pessoal e profissional."],
] as const;
export function CatalogPage({ data }: { data: Bootstrap }) {
  const query = new URLSearchParams(data.search);
  const category = data.path.startsWith("/categoria-curso/") || data.path.startsWith("/product-tag/") ? data.path.split("/")[2] : query.get("course_category") || query.get("categoria") || "";
  const list = data.catalog!;
  const pages = Math.ceil(list.total / list.limit);
  const selected = modalities.find(([slug]) => slug === category);
  const norm = (v: string) => v.normalize("NFKD").replace(/[\u0300-\u036f]/g, "").toLowerCase().replaceAll(" ", "-");
  const matchedCategory = data.categories?.find((v) => norm(v.slug) === norm(category) || norm(v.name).includes(norm(category)));
  const categoryTitle = selected?.[1] || matchedCategory?.name || (category ? category.replaceAll("-", " ") : "Produtos");
  function pageUrl(page: number) { const p = new URLSearchParams(data.search); p.set("paged", String(page)); return data.path + "?" + p.toString(); }
  return (
    <main id="conteudo" className="site-main opportunity-commerce woocommerce">
      <div className="container">
        <nav className="woocommerce-breadcrumb" aria-label="Navegação estrutural"><a href="/">Início</a><span aria-hidden="true">/</span><span>{categoryTitle}</span></nav>
        <header className="woocommerce-products-header">
          <h1 className="woocommerce-products-header__title page-title">{category ? categoryTitle : "Escolha como você vai estudar"}</h1>
          <p>Conheça todas as modalidades e produtos. A Opportunity EAD trabalha com pacotes de aprendizado; nossa equipe apresenta a melhor composição para o seu objetivo.</p>
        </header>
        <section className="course-category-browser" aria-labelledby="modalidades-title">
          <div className="section-heading"><p className="eyebrow">Modalidades de aprendizado</p><h2 id="modalidades-title">Todas as opções para você</h2></div>
          <div className="category-grid category-grid--catalog">
            {modalities.map(([slug, name, icon, description]) => {
              const count = data.categories?.find((v) => v.slug === slug)?.count || 0;
              return (
                <article className="category-card" key={slug}>
                  <span className="category-card__icon"><Icon name={icon} /></span>
                  <span className="category-card__body"><strong>{name}</strong><span>{description}</span><span>{count ? `${count} ${count === 1 ? "produto publicado" : "produtos publicados"}` : "Consulte os pacotes com a equipe"}</span></span>
                  <a className="text-link" href={"/categoria-curso/" + slug + "/"}>Ver {name}<Icon name="arrow" /></a>
                </article>
              );
            })}
          </div>
          {category && <div className="woocommerce-info" role="status">Mostrando produtos da categoria <strong>{categoryTitle}</strong>.{selected ? " " + selected[3] : ""} <a href="/produtos/">Ver todas as categorias</a></div>}
        </section>
        <form className="course-catalog-filters" action="/produtos/" method="get" role="search" aria-label="Pesquisar produtos">
          <div className="course-catalog-filters__field"><label htmlFor="course-search">Buscar produto pelo nome</label><input id="course-search" name="course_search" type="search" defaultValue={query.get("course_search") || ""} placeholder="Digite o nome do produto" /></div>
          <div className="course-catalog-filters__field"><label htmlFor="course-category">Modalidade</label><select id="course-category" name="course_category" defaultValue={category}><option value="">Todas as modalidades</option>{modalities.map(([slug, name]) => <option value={slug} key={slug}>{name}</option>)}</select></div>
          <button className="button button--primary" type="submit">Pesquisar</button>
          {(category || query.get("course_search")) && <a className="button button--ghost" href="/produtos/">Limpar filtros</a>}
        </form>
        {list.items.length ? <>
          <p className="woocommerce-result-count">Mostrando {(list.page - 1) * list.limit + 1}–{Math.min(list.page * list.limit, list.total)} de {list.total} produtos</p>
          <ul className="products columns-3 oe-course-grid">{list.items.map((course) => <CourseCard key={course.id} course={course} />)}</ul>
          {pages > 1 && <nav className="woocommerce-pagination" aria-label="Paginação dos produtos"><ul>{Array.from({ length: pages }, (_, i) => <li key={i}>{list.page === i + 1 ? <span className="current" aria-current="page">{i + 1}</span> : <a href={pageUrl(i + 1)}>{i + 1}</a>}</li>)}</ul></nav>}
        </> : <p className="woocommerce-info">Nenhum produto publicado nesta modalidade no momento. <a href="/agendar-atendimento/">Agende um atendimento</a> para conhecer os pacotes disponíveis.</p>}
      </div>
    </main>
  );
}
