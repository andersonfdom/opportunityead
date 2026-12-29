import { useState } from "react";
import parse from "html-react-parser";
import type { Course } from "../types";
import { api, money } from "../services/api";
export function CoursePage({ course }: { course: Course }) {
  const categories = course.categories.filter(
    (item) => item.kind === "product_tag" || item.slug !== "uncategorized",
  );
  const [error, setError] = useState("");
  const [imageBroken, setImageBroken] = useState(false);
  const [busy, setBusy] = useState(false);
  const [tab, setTab] = useState(
    course.description ? "description" : "attributes",
  );
  async function add(destination: string) {
    setBusy(true);
    try {
      await api("/cart/items", {
        method: "PUT",
        body: JSON.stringify({ course_id: course.id, quantity: 1 }),
      });
      location.href = destination;
    } catch (e) {
      setError((e as Error).message);
      setBusy(false);
    }
  }
  return (
    <main id="conteudo" className="site-main opportunity-commerce woocommerce">
      <div className="container">
        <nav
          className="woocommerce-breadcrumb"
          aria-label="Navegação estrutural"
        >
          <a href="/">Início</a>
          <span>/</span>
          <a href="/cursos/">Produtos</a>
          <span>/</span>
          <span>{course.title}</span>
        </nav>
        <div className="product">
          <div className="woocommerce-product-gallery images">
            {course.image && !imageBroken ? (
              <img
                src={course.image}
                alt={course.image_alt || course.title}
                onError={() => setImageBroken(true)}
              />
            ) : (
              <div className="oe-media-fallback" role="img" aria-label={course.title}>
                <strong>{course.title}</strong>
                <span>Opportunity EAD</span>
              </div>
            )}
          </div>
          <div className="summary entry-summary">
            <h1 className="product_title entry-title">{course.title}</h1>
            {course.hours && (
              <div className="opportunity-single-course-meta">
                {categories.length > 0 && (
                  <p>
                    <strong>Categoria: </strong>
                    {categories.map((cat, i) => (
                      <span key={cat.id}>
                        {i ? ", " : ""}
                        <a
                          href={
                            (cat.kind === "product_tag"
                              ? "/product-tag/"
                              : "/categoria-curso/") +
                            cat.slug +
                            "/"
                          }
                        >
                          {cat.name}
                        </a>
                      </span>
                    ))}
                  </p>
                )}
                <p className="opportunity-single-course-meta__hours">
                  <strong>Carga horária: </strong>
                  {course.hours} {course.hours === 1 ? "hora" : "horas"}
                </p>
              </div>
            )}
            {course.price !== null && Number(course.price) < 1 ? (
              <p className="woocommerce-info" role="status">
                Preço em atualização. Este produto ainda não pode ser comprado
                pelo site; fale com a equipe pelo{" "}
                <a href="https://wa.me/5511938769218?text=Ol%C3%A1!%20Quero%20saber%20o%20pre%C3%A7o%20e%20como%20comprar%20este%20produto." target="_blank" rel="noopener noreferrer">
                  WhatsApp (11) 93876-9218
                </a>{" "}
                ou pelo e-mail contato@opportunityead.com.
              </p>
            ) : course.price !== null && (
              <p className="price">
                {course.regular_price &&
                  Number(course.regular_price) > Number(course.price) && (
                    <del>{money(course.regular_price)} </del>
                  )}
                <strong>{money(course.price)}</strong>
              </p>
            )}
            <div className="woocommerce-product-details__short-description">
              {parse(course.excerpt)}
            </div>
            {course.purchasable && (
              <>
                <button
                  type="button"
                  className="single_add_to_cart_button button"
                  disabled={busy}
                  onClick={() => add("/finalizar-compra/")}
                >
                  {busy ? "Adicionando…" : "Comprar agora"}
                </button>{" "}
                <button
                  type="button"
                  className="button button--outline"
                  disabled={busy}
                  onClick={() => add("/carrinho/")}
                >
                  Adicionar ao carrinho
                </button>
              </>
            )}
            {error && (
              <p className="woocommerce-error" role="alert">
                {error}
              </p>
            )}
          </div>
          <div className="woocommerce-tabs wc-tabs-wrapper">
            <ul className="tabs wc-tabs" role="tablist">
              {course.description && (
                <li className={tab === "description" ? "active" : ""}>
                  <button
                    type="button"
                    role="tab"
                    id="tab-description"
                    aria-controls="panel-description"
                    aria-selected={tab === "description"}
                    onClick={() => setTab("description")}
                  >
                    Descrição
                  </button>
                </li>
              )}
              {Object.keys(course.attributes).length > 0 && (
                <li className={tab === "attributes" ? "active" : ""}>
                  <button
                    type="button"
                    role="tab"
                    id="tab-attributes"
                    aria-controls="panel-attributes"
                    aria-selected={tab === "attributes"}
                    onClick={() => setTab("attributes")}
                  >
                    Informação adicional
                  </button>
                </li>
              )}
            </ul>
            {tab === "description" ? (
              <div
                className="woocommerce-Tabs-panel entry-content"
                role="tabpanel"
                id="panel-description"
                aria-labelledby="tab-description"
              >
                {course.description && <h2>Descrição</h2>}
                {parse(course.description)}
              </div>
            ) : (
              <div
                className="woocommerce-Tabs-panel"
                role="tabpanel"
                id="panel-attributes"
                aria-labelledby="tab-attributes"
              >
                <h2>Informação adicional</h2>
                <table className="woocommerce-product-attributes shop_attributes">
                  <tbody>
                    {Object.entries(course.attributes).map(([key, value]) => (
                      <tr key={key}>
                        <th>{value.name}</th>
                        <td>{value.value}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        </div>
      </div>
    </main>
  );
}
