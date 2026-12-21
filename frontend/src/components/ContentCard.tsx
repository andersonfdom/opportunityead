import { Icon } from "./Icon";
import { plainText } from "../services/text";
export interface ContentItem {
  id: number;
  title: string;
  path: string;
  content: string;
  image?: string;
  published_at?: string;
}
export function ContentCard({ item }: { item: ContentItem }) {
  const words = plainText(item.content).split(" ");
  const excerpt =
    words.slice(0, 55).join(" ") + (words.length > 55 ? " […]" : "");
  const date = item.published_at
    ? new Date(item.published_at.replace(" ", "T") + "Z").toLocaleDateString(
        "pt-BR",
        { day: "numeric", month: "long", year: "numeric", timeZone: "UTC" },
      )
    : "";
  return (
    <article id={"post-" + item.id} className="content-card">
      {item.image ? (
        <a
          className="content-card__media"
          href={item.path}
          tabIndex={-1}
          aria-hidden="true"
        >
          <img src={item.image} alt="" loading="lazy" />
        </a>
      ) : (
        <div
          className="content-card__media content-card__media--fallback"
          aria-hidden="true"
        >
          <Icon name="book" />
        </div>
      )}
      <div className="content-card__body">
        {date && <p className="content-card__meta">{date}</p>}
        <h2>
          <a href={item.path}>{item.title}</a>
        </h2>
        <p>{excerpt}</p>
        <a className="text-link" href={item.path}>
          Ler mais
          <Icon name="arrow" />
        </a>
      </div>
    </article>
  );
}
