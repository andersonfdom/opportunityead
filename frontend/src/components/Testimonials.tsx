import { useEffect, useRef, useState } from "react";
import { api } from "../services/api";
import { Icon } from "./Icon";
interface Testimonial {
  id: number;
  name: string;
  description: string;
  accessible_description: string;
  video_url: string;
  image: string;
}
function player(url: string) {
  if (url.startsWith("/media/")) return { local: true, url };
  try {
    const value = new URL(url);
    if (
      [
        "youtu.be",
        "youtube.com",
        "www.youtube.com",
        "www.youtube-nocookie.com",
      ].includes(value.hostname)
    ) {
      const id =
        value.hostname === "youtu.be"
          ? value.pathname.slice(1)
          : value.searchParams.get("v") || value.pathname.split("/").pop();
      if (id && /^[A-Za-z0-9_-]{6,20}$/.test(id))
        return {
          local: false,
          url:
            "https://www.youtube-nocookie.com/embed/" +
            id +
            "?rel=0&autoplay=1",
        };
    } else if (["vimeo.com", "player.vimeo.com"].includes(value.hostname)) {
      const id = value.pathname.split("/").filter(Boolean).pop();
      if (id && /^\d+$/.test(id))
        return {
          local: false,
          url: "https://player.vimeo.com/video/" + id + "?dnt=1&autoplay=1",
        };
    }
  } catch {}
  return null;
}
export function Testimonials({
  settings,
}: {
  settings: Record<string, string>;
}) {
  const [items, setItems] = useState<Testimonial[]>([]);
  const [active, setActive] = useState<Testimonial>();
  const [index, setIndex] = useState(0);
  const track = useRef<HTMLUListElement>(null);
  const dialog = useRef<HTMLDialogElement>(null);
  const opener = useRef<HTMLElement | null>(null);
  useEffect(() => {
    api<Testimonial[]>("/testimonials")
      .then((rows) =>
        setItems(rows.filter((v) => player(v.video_url)).slice(0, 24)),
      )
      .catch(() => {});
  }, []);
  useEffect(() => {
    if (active) {
      dialog.current?.showModal();
      document.body.classList.add("is-video-modal-open");
    }
    return () => document.body.classList.remove("is-video-modal-open");
  }, [active]);
  function close() {
    dialog.current?.close();
    setActive(undefined);
    opener.current?.focus();
  }
  function move(next: number) {
    next = Math.max(0, Math.min(items.length - 1, next));
    setIndex(next);
    const el = track.current?.children[next] as HTMLElement | undefined;
    if (el && track.current)
      track.current.scrollTo({
        left: el.offsetLeft - track.current.offsetLeft,
        behavior: matchMedia("(prefers-reduced-motion: reduce)").matches
          ? "auto"
          : "smooth",
      });
  }
  if (!items.length) return null;
  const media = active ? player(active.video_url) : null;
  return (
    <section
      className="section video-testimonials section--soft"
      id="depoimentos"
      aria-labelledby="video-testimonials-title"
    >
      <div className="container">
        <div className="section-heading section-heading--center">
          <p className="eyebrow">
            {settings.testimonials_eyebrow || "Depoimentos"}
          </p>
          <h2 id="video-testimonials-title">
            {settings.testimonials_title ||
              "Histórias de sucesso que começaram aqui"}
          </h2>
        </div>
        <div
          className="video-carousel"
          role="region"
          aria-roledescription="carrossel"
          aria-label="Depoimentos em vídeo"
        >
          <div className="video-carousel__toolbar">
            <p className="video-carousel__instructions">
              Use as setas ou deslize para navegar.
            </p>
            <div className="video-carousel__arrows">
              <button
                className="video-carousel__arrow"
                type="button"
                aria-label="Depoimento anterior"
                disabled={index === 0}
                onClick={() => move(index - 1)}
              >
                <Icon name="chevron-left" />
              </button>
              <button
                className="video-carousel__arrow"
                type="button"
                aria-label="Próximo depoimento"
                disabled={index === items.length - 1}
                onClick={() => move(index + 1)}
              >
                <Icon name="chevron-right" />
              </button>
            </div>
          </div>
          <ul
            className="video-carousel__track"
            ref={track}
            tabIndex={0}
            onKeyDown={(e) => {
              if (e.key === "ArrowRight") {
                e.preventDefault();
                move(index + 1);
              }
              if (e.key === "ArrowLeft") {
                e.preventDefault();
                move(index - 1);
              }
            }}
            onScroll={() => {
              const el = track.current;
              if (!el) return;
              const distances = Array.from(el.children).map((v) =>
                Math.abs(
                  (v as HTMLElement).offsetLeft - el.offsetLeft - el.scrollLeft,
                ),
              );
              setIndex(distances.indexOf(Math.min(...distances)));
            }}
          >
            {items.map((item) => (
              <li className="video-carousel__slide" key={item.id}>
                <button
                  type="button"
                  className="video-testimonial-card"
                  aria-haspopup="dialog"
                  aria-label={
                    "Assistir: " +
                    (item.accessible_description ||
                      "Depoimento em vídeo de " + item.name)
                  }
                  onClick={(e) => {
                    opener.current = e.currentTarget;
                    setActive(item);
                  }}
                >
                  <span className="video-testimonial-card__media">
                    {item.image ? (
                      <img
                        className="video-testimonial-card__image"
                        src={item.image}
                        alt={item.accessible_description}
                        loading="lazy"
                      />
                    ) : (
                      <span className="video-testimonial-card__placeholder">
                        <Icon name="play" />
                      </span>
                    )}
                    <span className="video-testimonial-card__play">
                      <Icon name="play" />
                    </span>
                  </span>
                  <span className="video-testimonial-card__copy">
                    <strong>{item.name}</strong>
                    {item.description && <span>{item.description}</span>}
                  </span>
                </button>
              </li>
            ))}
          </ul>
          <div
            className="video-carousel__dots"
            role="group"
            aria-label="Selecionar depoimento"
          >
            {items.map((v, i) => (
              <button
                className="video-carousel__dot"
                key={v.id}
                type="button"
                aria-label={"Ir para o depoimento " + (i + 1)}
                aria-current={index === i ? "true" : undefined}
                onClick={() => move(i)}
              />
            ))}
          </div>
        </div>
      </div>
      {active && (
        <dialog
          className="oe-video-dialog video-modal__dialog"
          ref={dialog}
          onCancel={(e) => {
            e.preventDefault();
            close();
          }}
          onClick={(e) => {
            if (e.target === dialog.current) close();
          }}
          aria-label={
            active.accessible_description ||
            "Depoimento em vídeo de " + active.name
          }
        >
          <button
            type="button"
            className="video-modal__close"
            onClick={close}
            aria-label="Fechar vídeo"
          >
            <Icon name="close" />
          </button>
          <div className="video-modal__player">
            {media?.local ? (
              <video
                src={media.url}
                controls
                autoPlay
                aria-label={active.accessible_description}
              />
            ) : (
              media && (
                <iframe
                  src={media.url}
                  title={active.accessible_description || active.name}
                  allow="autoplay; fullscreen; picture-in-picture"
                  allowFullScreen
                />
              )
            )}
          </div>
        </dialog>
      )}
    </section>
  );
}
