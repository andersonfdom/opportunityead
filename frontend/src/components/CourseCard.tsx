import type { Course } from "../types";
import { Icon } from "./Icon";
import { api, money } from "../services/api";
import { useState } from "react";
import { plainText } from "../services/text";
export function CourseCard({ course, featured = false }: { course: Course; featured?: boolean }) {
  const excerpt = plainText(course.excerpt || course.description).split(" ");
  const summary = excerpt.slice(0, 18).join(" ") + (excerpt.length > 18 ? "…" : "");
  const category = course.categories.find((item) => item.kind === "product_tag" || item.slug !== "uncategorized");
  const [busy, setBusy] = useState(false); const [error, setError] = useState(""); const [imageBroken, setImageBroken] = useState(false);
  async function add(destination: string) {
    setBusy(true);
    try { await api("/cart/items", { method: "PUT", body: JSON.stringify({ course_id: course.id, quantity: 1 }) }); location.href = destination; }
    catch (e) { setError((e as Error).message); setBusy(false); }
  }
  const testPrice = course.price !== null && Number(course.price) < 1;
  const price = testPrice
    ? <p className="price oe-price-update">Preço em atualização</p>
    : course.price !== null && <p className="price"><strong>{money(course.price)}</strong></p>;
  const actions = course.purchasable ? (<>
    <button className="button button--primary" type="button" disabled={busy} onClick={() => add("/finalizar-compra/")}>{busy ? "Adicionando…" : "Comprar agora"}</button>
    <button className="button button--outline" type="button" disabled={busy} onClick={() => add("/carrinho/")}>Adicionar ao carrinho</button>
  </>) : (
    <a className="button button--primary" target="_blank" rel="noopener noreferrer"
      href={"https://wa.me/5511938769218?text=" + encodeURIComponent("Olá! Quero saber o preço e como comprar: " + course.title)}>
      Falar com a equipe
    </a>
  );
  if (featured) return (
    <article className="course-card">
      <a className="course-card__media" href={course.path} tabIndex={-1} aria-hidden="true">{course.image && !imageBroken ? <img src={course.image} alt="" loading="lazy" onError={() => setImageBroken(true)} /> : <Icon name="book" />}</a>
      <div className="course-card__body">
        {category && <p className="course-card__category">{category.name}</p>}
        <h4><a href={course.path}>{course.title}</a></h4>
        {course.hours && <p className="course-card__hours"><Icon name="clock" />{course.hours} {course.hours === 1 ? "hora" : "horas"}</p>}
        {summary && <p>{summary}</p>}{price}
        {actions}{error && <p role="alert">{error}</p>}
        <a className="text-link" href={course.path}>Conhecer o produto<Icon name="arrow" /></a>
      </div>
    </article>
  );
  return (
    <li className="product">
      <a href={course.path} className="woocommerce-LoopProduct-link woocommerce-loop-product__link">
        {course.image && !imageBroken ? <img src={course.image} alt={course.image_alt || course.title} loading="lazy" onError={() => setImageBroken(true)} /> : <span className="oe-media-fallback" role="img" aria-label={course.title}><strong>{course.title}</strong><span>Opportunity EAD</span></span>}
        <h2 className="woocommerce-loop-product__title">{course.title}</h2>
        {category && <p className="opportunity-product-category">{category.name}</p>}
        {course.hours && <p className="opportunity-product-hours"><span aria-hidden="true">◷</span> {course.hours} {course.hours === 1 ? "hora" : "horas"}</p>}
        {price}
      </a>
      {actions}{error && <p role="alert">{error}</p>}
    </li>
  );
}
