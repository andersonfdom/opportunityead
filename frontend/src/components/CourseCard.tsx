import type { Course } from "../types";
import { Icon } from "./Icon";
import { api, money } from "../services/api";
import { useState } from "react";
import { plainText } from "../services/text";
export function CourseCard({
  course,
  featured = false,
}: {
  course: Course;
  featured?: boolean;
}) {
  const excerpt = plainText(course.excerpt || course.description).split(" ");
  const summary =
    excerpt.slice(0, 18).join(" ") + (excerpt.length > 18 ? "…" : "");
  const category = course.categories.find(
    (item) => item.kind === "product_tag" || item.slug !== "uncategorized",
  );
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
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
  if (featured)
    return (
      <article className="course-card">
        <a
          className="course-card__media"
          href={course.path}
          tabIndex={-1}
          aria-hidden="true"
        >
          {course.image ? (
            <img src={course.image} alt="" loading="lazy" />
          ) : (
            <Icon name="book" />
          )}
        </a>
        <div className="course-card__body">
          {category && <p className="course-card__category">{category.name}</p>}
          <h4>
            <a href={course.path}>{course.title}</a>
          </h4>
          {course.hours && (
            <p className="course-card__hours">
              <Icon name="clock" />
              {course.hours} {course.hours === 1 ? "hora" : "horas"}
            </p>
          )}
          {summary && <p>{summary}</p>}
          {course.price !== null && (
            <span className="price course-card__price">
              {course.regular_price &&
                Number(course.regular_price) > Number(course.price) && (
                  <del>{money(course.regular_price)} </del>
                )}
              <strong>{money(course.price)}</strong>
            </span>
          )}
          {course.purchasable && (
            <>
              <button
                className="button button--primary"
                type="button"
                disabled={busy}
                onClick={() => add("/finalizar-compra/")}
              >
                {busy ? "Adicionando…" : "Comprar agora"}
              </button>
              <button
                className="button button--outline"
                type="button"
                disabled={busy}
                onClick={() => add("/carrinho/")}
              >
                Adicionar ao carrinho
              </button>
            </>
          )}
          {error && <p role="alert">{error}</p>}
          <a className="text-link" href={course.path}>
            Conhecer o produto
            <Icon name="arrow" />
          </a>
        </div>
      </article>
    );
  return (
    <li className="product">
      <a
        href={course.path}
        className="woocommerce-LoopProduct-link woocommerce-loop-product__link"
      >
        <img
          src={course.image || "/theme/woocommerce/images/placeholder.webp"}
          alt={course.image_alt || course.title}
          loading="lazy"
        />
        <h2 className="woocommerce-loop-product__title">{course.title}</h2>
        {category && (
          <p className="opportunity-product-category">{category.name}</p>
        )}
        {course.hours && (
          <p className="opportunity-product-hours">
            <span aria-hidden="true">◷</span> {course.hours}{" "}
            {course.hours === 1 ? "hora" : "horas"}
          </p>
        )}
        {course.price !== null && (
          <span className="price">
            {course.regular_price &&
              Number(course.regular_price) > Number(course.price) && (
                <del>{money(course.regular_price)} </del>
              )}
            <strong>{money(course.price)}</strong>
          </span>
        )}
      </a>
      {course.purchasable && (
        <>
          <button
            className="button"
            type="button"
            disabled={busy}
            onClick={() => add("/finalizar-compra/")}
          >
            {busy ? "Adicionando…" : "Comprar agora"}
          </button>
          <button
            className="button button--outline"
            type="button"
            disabled={busy}
            onClick={() => add("/carrinho/")}
          >
            Adicionar ao carrinho
          </button>
        </>
      )}
      {error && <p role="alert">{error}</p>}
    </li>
  );
}
