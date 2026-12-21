import { useEffect, useState } from "react";
import type { FormEvent } from "react";
import { api } from "../services/api";
type Row = Record<string, unknown>;
type Menu = { id: number; parent: number; label: string; url: string };
export function ContentTools({ csrf }: { csrf: string }) {
  const [mode, setMode] = useState("settings");
  const [rows, setRows] = useState<Row[]>([]);
  const [settings, setSettings] = useState<Record<string, string>>();
  const [menu, setMenu] = useState<Menu[]>([]);
  const [editing, setEditing] = useState<Row>();
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [refresh, setRefresh] = useState(0);
  useEffect(() => {
    setBusy(true);
    setError("");
    const controller = new AbortController();
    api<Row[] | Record<string, string> | { items: Menu[] }>("/admin/" + mode, {
      signal: controller.signal,
    })
      .then((value) => {
        if (controller.signal.aborted) return;
        if (mode === "settings") setSettings(value as Record<string, string>);
        else if (mode === "menus") setMenu((value as { items: Menu[] }).items);
        else setRows(value as Row[]);
      })
      .catch((e) => {
        if (!controller.signal.aborted) setError(e.message);
      })
      .finally(() => {
        if (!controller.signal.aborted) setBusy(false);
      });
    return () => controller.abort();
  }, [mode, refresh]);
  async function save(path: string, method: string, data: unknown) {
    setBusy(true);
    setError("");
    try {
      await api("/admin/" + path, {
        method,
        headers: { "X-CSRF-Token": csrf },
        body: JSON.stringify(data),
      });
      setMessage("Alterações salvas.");
      setEditing(undefined);
      setRefresh((v) => v + 1);
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  function saveSettings(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const data: Record<string, unknown> = Object.fromEntries(
      new FormData(e.currentTarget),
    );
    for (const key of [
      "checkout_voce_product_id",
      "checkout_familia_product_id",
      "checkout_eja_product_id",
    ])
      data[key] = data[key] ? Number(data[key]) : null;
    void save("settings", "PUT", data);
  }
  function saveCategory(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const data = Object.fromEntries(new FormData(e.currentTarget));
    void save(
      "categories" + (editing?.id ? "/" + editing.id : ""),
      editing?.id ? "PUT" : "POST",
      { ...data, parent_id: data.parent_id ? Number(data.parent_id) : null },
    );
  }
  async function upload(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setBusy(true);
    setError("");
    try {
      const data = new FormData(e.currentTarget);
      const value = await api<{ url: string }>("/admin/media", {
        method: "POST",
        headers: { "X-CSRF-Token": csrf },
        body: data,
      });
      setMessage("Arquivo disponível em " + value.url);
      setRefresh((v) => v + 1);
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  return (
    <section>
      <nav className="oe-admin-nav" aria-label="Configurações e biblioteca">
        {Object.entries({
          settings: "Dados do site",
          menus: "Menu",
          categories: "Categorias e tags",
          media: "Biblioteca",
          comments: "Comentários",
          "legacy-definitions": "Configurações legadas",
        }).map(([key, label]) => (
          <button
            className="button button--ghost"
            key={key}
            onClick={() => {
              setMode(key);
              setRows([]);
              setEditing(undefined);
              setMessage("");
            }}
          >
            {label}
          </button>
        ))}
      </nav>
      {error && <p role="alert">{error}</p>}
      {message && <p role="status">{message}</p>}
      {busy && <p role="status">Carregando…</p>}
      {mode === "settings" && settings && (
        <form className="oe-admin-editor" onSubmit={saveSettings}>
          {Object.entries({
            name: "Nome do site",
            description: "Descrição",
            whatsapp: "WhatsApp (número com DDI)",
            booking_url: "Link de agendamento",
            login_url: "Link de acesso à plataforma",
            public_email: "E-mail público",
            public_phone: "Telefone público",
            address: "Endereço",
            instagram_url: "Instagram",
            facebook_url: "Facebook",
            testimonials_eyebrow: "Texto superior dos depoimentos",
            testimonials_title: "Título dos depoimentos",
            booking_instruction: "Instrução de agendamento",
            whatsapp_message_default: "Mensagem padrão do WhatsApp",
            whatsapp_message_representative: "WhatsApp — representante",
            whatsapp_message_franchisee: "WhatsApp — franqueado",
            whatsapp_message_products: "WhatsApp — produtos",
            checkout_voce_product_id:
              "ID do produto no novo sistema — plano Você",
            checkout_familia_product_id:
              "ID do produto no novo sistema — plano Família",
            checkout_eja_product_id: "ID do produto no novo sistema — plano EJA",
          }).map(([key, label]) => (
            <label key={key}>
              {label}
              <input name={key} defaultValue={settings[key] || ""} />
            </label>
          ))}
          <button className="button" disabled={busy}>
            Salvar
          </button>
        </form>
      )}
      {mode === "menus" && (
        <section className="oe-admin-editor">
          {menu.map((item, index) => (
            <div key={item.id} className="oe-admin-actions">
              <label>
                Texto
                <input
                  value={item.label}
                  onChange={(e) =>
                    setMenu(
                      menu.map((v, i) =>
                        i === index ? { ...v, label: e.target.value } : v,
                      ),
                    )
                  }
                />
              </label>
              <label>
                Destino
                <input
                  value={item.url}
                  onChange={(e) =>
                    setMenu(
                      menu.map((v, i) =>
                        i === index ? { ...v, url: e.target.value } : v,
                      ),
                    )
                  }
                />
              </label>
              <label>
                Item superior
                <select
                  value={item.parent}
                  onChange={(e) =>
                    setMenu(
                      menu.map((v, i) =>
                        i === index
                          ? { ...v, parent: Number(e.target.value) }
                          : v,
                      ),
                    )
                  }
                >
                  <option value={0}>Principal</option>
                  {menu
                    .filter((v) => !v.parent && v.id !== item.id)
                    .map((v) => (
                      <option key={v.id} value={v.id}>
                        {v.label}
                      </option>
                    ))}
                </select>
              </label>
              <button
                className="oe-text-button"
                disabled={!index}
                onClick={() => {
                  const next = [...menu];
                  [next[index - 1], next[index]] = [
                    next[index],
                    next[index - 1],
                  ];
                  setMenu(next);
                }}
              >
                Subir
              </button>
              <button
                className="oe-text-button"
                onClick={() =>
                  setMenu(
                    menu
                      .filter((v) => v.id !== item.id)
                      .map((v) =>
                        v.parent === item.id ? { ...v, parent: 0 } : v,
                      ),
                  )
                }
              >
                Remover do menu
              </button>
            </div>
          ))}
          <div className="oe-admin-actions">
            <button
              className="button button--ghost"
              onClick={() =>
                setMenu([
                  ...menu,
                  {
                    id: Math.max(0, ...menu.map((v) => v.id)) + 1,
                    parent: 0,
                    label: "",
                    url: "/",
                  },
                ])
              }
            >
              Adicionar item
            </button>
            <button
              className="button"
              disabled={busy}
              onClick={() => save("menus", "PUT", { items: menu })}
            >
              Salvar menu
            </button>
          </div>
        </section>
      )}
      {mode === "categories" && (
        <>
          <button
            className="button"
            onClick={() => setEditing({ kind: "product_cat" })}
          >
            Adicionar categoria ou tag
          </button>
          {editing && (
            <form className="oe-admin-editor" onSubmit={saveCategory}>
              <label>
                Nome
                <input
                  name="name"
                  defaultValue={String(editing.name || "")}
                  required
                />
              </label>
              <label>
                Slug
                <input
                  name="slug"
                  defaultValue={String(editing.slug || "")}
                  required
                  readOnly={Boolean(editing.id)}
                  pattern="[a-z0-9]+(-[a-z0-9]+)*"
                />
              </label>
              <label>
                Tipo
                <select
                  name="kind"
                  defaultValue={String(editing.kind || "product_cat")}
                >
                  <option value="product_cat">Categoria de produto</option>
                  <option value="product_tag">Tag de produto</option>
                  <option value="category">Categoria de post</option>
                  <option value="post_tag">Tag de post</option>
                </select>
              </label>
              <label>
                Categoria superior
                <select
                  name="parent_id"
                  defaultValue={String(editing.parent_id || "")}
                >
                  <option value="">Nenhuma</option>
                  {rows
                    .filter((r) => r.id !== editing.id)
                    .map((r) => (
                      <option key={String(r.id)} value={String(r.id)}>
                        {String(r.name)}
                      </option>
                    ))}
                </select>
              </label>
              <label>
                Descrição
                <textarea
                  name="description"
                  defaultValue={String(editing.description || "")}
                />
              </label>
              <button className="button" disabled={busy}>
                Salvar
              </button>
            </form>
          )}
          <ul>
            {rows.map((row) => (
              <li key={String(row.id)}>
                {String(row.name)} ({String(row.kind)}){" "}
                <button
                  className="oe-text-button"
                  onClick={() => setEditing(row)}
                >
                  Editar
                </button>
              </li>
            ))}
          </ul>
        </>
      )}
      {mode === "media" && (
        <>
          <form className="oe-admin-editor" onSubmit={upload}>
            <label>
              Imagem, vídeo ou PDF — até 10 MB
              <input
                name="file"
                type="file"
                accept=".jpg,.jpeg,.png,.webp,.mp4,.webm,.pdf"
                required
              />
            </label>
            <button className="button" disabled={busy}>
              Enviar arquivo
            </button>
          </form>
          <p>
            {rows.length} arquivos. Use a URL na capa do produto ou depoimento.
          </p>
          <div className="oe-admin-scroll">
            <table className="oe-admin-table">
              <thead>
                <tr>
                  <th>Arquivo</th>
                  <th>URL</th>
                </tr>
              </thead>
              <tbody>
                {rows.map((r) => (
                  <tr key={String(r.url)}>
                    <td>
                      <a href={String(r.url)} target="_blank" rel="noreferrer">
                        {String(r.name)}
                      </a>
                    </td>
                    <td>{String(r.url)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      )}
      {mode === "comments" &&
        rows.map((row) => (
          <article className="oe-admin-editor" key={String(row.id)}>
            <p>
              <strong>{String(row.comment_author)}</strong> ·{" "}
              {String(row.comment_date)}
            </p>
            <p>{String(row.comment_content)}</p>
            <button
              className="button button--ghost"
              disabled={busy}
              onClick={() =>
                save("comments/" + row.id + "/check-spam", "POST", {})
              }
            >
              Consultar antispam
            </button>
            <label>
              Moderação
              <select
                value={String(row.comment_approved)}
                onChange={(e) =>
                  save("comments/" + row.id, "PATCH", {
                    status: e.target.value,
                  })
                }
              >
                <option value="0">Pendente</option>
                <option value="1">Aprovado</option>
                <option value="spam">Spam</option>
                <option value="trash">Lixeira</option>
              </select>
            </label>
          </article>
        ))}
      {mode === "legacy-definitions" && (
        <>
          <p>
            Definições preservadas dos plugins inativos e registros de origem.
          </p>
          {rows.map((row) => (
            <details key={String(row.id)}>
              <summary>
                {String(row.source)} · #{String(row.legacy_id)}
              </summary>
              <pre style={{ whiteSpace: "pre-wrap", overflowWrap: "anywhere" }}>
                {JSON.stringify(row.data, null, 2)}
              </pre>
            </details>
          ))}
        </>
      )}
    </section>
  );
}
