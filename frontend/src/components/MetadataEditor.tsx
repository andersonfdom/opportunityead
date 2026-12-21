import { useEffect, useState } from "react";
import type { FormEvent } from "react";
import { api } from "../services/api";
import type { Category } from "../types";
interface Metadata {
  kind?: string;
  image: string;
  image_alt: string;
  sku: string | null;
  category_ids: number[];
  sold_individually: boolean;
}
export function MetadataEditor({
  id,
  kind,
  seo,
  csrf,
}: {
  id: number;
  kind: "pages" | "courses";
  seo: Record<string, string>;
  csrf: string;
}) {
  const [metadata, setMetadata] = useState<Metadata>();
  const [categories, setCategories] = useState<Category[]>([]);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  useEffect(() => {
    const controller = new AbortController();
    setMetadata(undefined);
    setError("");
    Promise.all([
      api<Metadata>("/admin/" + kind + "/" + id + "/metadata", {
        signal: controller.signal,
      }),
      api<Category[]>("/categories", { signal: controller.signal }),
    ])
      .then(([a, b]) => {
        if (controller.signal.aborted) return;
        setMetadata(a);
        setCategories(
          b.filter((v) =>
            (kind === "courses"
              ? ["product_cat", "product_tag"]
              : ["category", "post_tag"]
            ).includes(v.kind),
          ),
        );
      })
      .catch((e) => {
        if (!controller.signal.aborted) setError(e.message);
      });
    return () => controller.abort();
  }, [id, kind]);
  async function save(e: FormEvent<HTMLFormElement>, isSeo: boolean) {
    e.preventDefault();
    setError("");
    setMessage("");
    const form = new FormData(e.currentTarget);
    const payload = isSeo
      ? Object.fromEntries(form)
      : kind === "pages"
        ? { category_ids: form.getAll("category_ids").map(Number) }
        : {
            ...Object.fromEntries(form),
            category_ids: form.getAll("category_ids").map(Number),
            sold_individually: form.get("sold_individually") === "on",
            sku: form.get("sku") || null,
          };
    try {
      await api(
        "/admin/" +
          (isSeo ? "seo/" + kind + "/" + id : kind + "/" + id + "/metadata"),
        {
          method: "PUT",
          headers: { "X-CSRF-Token": csrf },
          body: JSON.stringify(payload),
        },
      );
      setMessage("Metadados salvos.");
    } catch (e) {
      setError((e as Error).message);
    }
  }
  return (
    <section key={id}>
      {error && <p role="alert">{error}</p>}
      {message && <p role="status">{message}</p>}
      <details>
        <summary>SEO</summary>
        <form className="oe-admin-editor" onSubmit={(e) => save(e, true)}>
          {[
            ["title", "Título SEO", "_yoast_wpseo_title"],
            ["description", "Descrição SEO", "_yoast_wpseo_metadesc"],
            ["canonical", "URL canonical", "_yoast_wpseo_canonical"],
          ].map(([name, label, key]) => (
            <label key={name}>
              {label}
              <input name={name} defaultValue={seo[key] || ""} />
            </label>
          ))}
          <button className="button">Salvar SEO</button>
        </form>
      </details>
      {metadata && (kind === "courses" || metadata.kind === "post") && (
        <details>
          <summary>
            {kind === "courses"
              ? "Capa, categorias e SKU"
              : "Categorias e tags"}
          </summary>
          <form className="oe-admin-editor" onSubmit={(e) => save(e, false)}>
            {kind === "courses" && (
              <>
                <label>
                  URL da imagem
                  <input name="image" defaultValue={metadata.image} />
                </label>
                <label>
                  Texto alternativo
                  <input name="image_alt" defaultValue={metadata.image_alt} />
                </label>
                <label>
                  SKU
                  <input name="sku" defaultValue={metadata.sku || ""} />
                </label>
              </>
            )}
            <fieldset>
              <legend>Categorias e tags</legend>
              {categories.map((c) => (
                <label key={c.id}>
                  <input
                    type="checkbox"
                    name="category_ids"
                    value={c.id}
                    defaultChecked={metadata.category_ids.includes(c.id)}
                  />
                  {c.name}
                </label>
              ))}
            </fieldset>
            {kind === "courses" && (
              <label>
                <input
                  type="checkbox"
                  name="sold_individually"
                  defaultChecked={metadata.sold_individually}
                />
                Venda individual
              </label>
            )}
            <button className="button">Salvar metadados</button>
          </form>
        </details>
      )}
    </section>
  );
}
