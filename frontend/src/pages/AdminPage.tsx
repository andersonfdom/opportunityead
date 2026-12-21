import { useEffect, useState } from "react";
import { JobResolution } from "../components/JobResolution";
import type { FormEvent } from "react";
import { IntegrationAdmin, OrderActions } from "../components/IntegrationAdmin";
import { CouponAdmin } from "../components/CouponAdmin";
import { MetadataEditor } from "../components/MetadataEditor";
import { ContentTools } from "../components/ContentTools";
import { NativePluginAdmin } from "../components/NativePluginAdmin";
import { api, money } from "../services/api";
import type { User } from "../types";

type Row = Record<string, unknown>;
type Section =
  | "pages"
  | "courses"
  | "leads"
  | "orders"
  | "testimonials"
  | "masters"
  | "imports"
  | "jobs"
  | "tools"
  | "coupons"
  | "native_plugins"
  | "integrations";
const sections: Record<Section, string> = {
  pages: "Páginas",
  courses: "Produtos",
  leads: "Solicitações",
  orders: "Pedidos",
  testimonials: "Depoimentos",
  masters: "Másteres",
  imports: "Importar produtos",
  jobs: "Envios e matrículas",
  tools: "Conteúdo e configurações",
  coupons: "Cupons",
  integrations: "Integrações",
  native_plugins: "Formulários e agenda",
};
const statuses = {
  draft: "Rascunho",
  publish: "Publicado",
  archived: "Arquivado",
};

export function AdminPage() {
  const [session, setSession] = useState<{ user: User; csrf: string }>();
  const [denied, setDenied] = useState(false);
  const [section, setSection] = useState<Section>("pages");
  const [rows, setRows] = useState<Row[]>([]);
  const [editing, setEditing] = useState<Row>();
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [page, setPage] = useState(1);
  const [total, setTotal] = useState(0);
  const [busy, setBusy] = useState(false);
  const [refresh, setRefresh] = useState(0);
  const [importFile, setImportFile] = useState<File>();
  const [report, setReport] = useState<Row>();
  useEffect(() => {
    api<{ user: User; csrf: string }>("/auth/me")
      .then((value) => {
        if (value.user.role === "admin") setSession(value);
        else setDenied(true);
      })
      .catch(() => setDenied(true));
  }, []);
  useEffect(() => {
    if (
      !session ||
      [
        "imports",
        "tools",
        "coupons",
        "integrations",
        "native_plugins",
      ].includes(section)
    ) {
      setBusy(false);
      setError("");
      return;
    }
    setBusy(true);
    setError("");
    const controller = new AbortController();
    api<Row[] | { items: Row[]; total: number }>(
      "/admin/" + section + "?page=" + page,
      { signal: controller.signal },
    )
      .then((value) => {
        if (controller.signal.aborted) return;
        setRows(Array.isArray(value) ? value : value.items);
        setTotal(Array.isArray(value) ? value.length : value.total);
      })
      .catch((e) => {
        if (!controller.signal.aborted) setError(e.message);
      })
      .finally(() => {
        if (!controller.signal.aborted) setBusy(false);
      });
    return () => controller.abort();
  }, [session, section, page, refresh]);
  async function mutate(path: string, method: string, payload: unknown) {
    if (!session) return;
    return api("/admin/" + path, {
      method,
      headers: { "X-CSRF-Token": session.csrf },
      body: JSON.stringify(payload),
    });
  }
  async function save(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!editing) return;
    setError("");
    setBusy(true);
    const raw = Object.fromEntries(new FormData(event.currentTarget));
    let payload: Row = { ...raw };
    if (section === "courses")
      for (const k of ["hours", "price", "regular_price"])
        payload[k] = raw[k] === "" ? null : Number(raw[k]);
    if (section === "testimonials") payload.position = Number(raw.position);
    if (section === "masters") {
      payload.authorized = raw.authorized === "on";
      payload.age = raw.age ? Number(raw.age) : null;
      payload.email = raw.email || null;
      delete payload.uf;
    }
    try {
      const id = section === "masters" ? raw.uf : editing.id;
      await mutate(
        section + (id ? "/" + id : ""),
        section === "masters" || (section === "testimonials" && id)
          ? "PUT"
          : !id
            ? "POST"
            : "PATCH",
        payload,
      );
      setEditing(undefined);
      setNotice("Alterações salvas.");
      setRefresh((v) => v + 1);
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  async function importCourses(apply: boolean) {
    if (!importFile || !session) return;
    setBusy(true);
    setError("");
    const form = new FormData();
    form.set("file", importFile);
    form.set("apply", String(apply));
    try {
      const result = await api<Row>("/admin/imports/courses", {
        method: "POST",
        headers: { "X-CSRF-Token": session.csrf },
        body: form,
      });
      setReport(result);
      setNotice(
        apply
          ? "Importação concluída."
          : "Prévia pronta. Confira o relatório antes de aplicar.",
      );
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  function field(
    name: string,
    label: string,
    kind = "text",
    options?: Record<string, string>,
  ) {
    const master =
      section === "masters" && editing?.data ? (editing.data as Row) : {};
    const value = editing?.[name] ?? master[name] ?? "";
    return (
      <label key={name}>
        {label}
        {kind === "textarea" ? (
          <textarea name={name} defaultValue={String(value)} />
        ) : kind === "select" ? (
          <select name={name} defaultValue={String(value)}>
            {Object.entries(options || {}).map(([key, text]) => (
              <option key={key} value={key}>
                {text}
              </option>
            ))}
          </select>
        ) : kind === "checkbox" ? (
          <input type="checkbox" name={name} defaultChecked={Boolean(value)} />
        ) : (
          <input
            name={name}
            type={kind}
            defaultValue={String(value)}
            step={kind === "number" ? "any" : undefined}
            required={["title", "name", "uf"].includes(name)}
          />
        )}
      </label>
    );
  }
  return (
    <main id="conteudo" className="site-main section">
      <div className="container" aria-busy={busy}>
        <h1>Administração</h1>
        {denied ? (
          <p>
            Acesso restrito.{" "}
            <a href="/minha-conta/">Entre com sua conta de administrador.</a>
          </p>
        ) : !session ? (
          <p role="status">Verificando acesso…</p>
        ) : (
          <>
            <nav className="oe-admin-nav" aria-label="Administração">
              {(Object.keys(sections) as Section[]).map((key) => (
                <button
                  className="button button--ghost"
                  key={key}
                  aria-pressed={section === key}
                  onClick={() => {
                    setSection(key);
                    setEditing(undefined);
                    setRows([]);
                    setPage(1);
                    setNotice("");
                  }}
                >
                  {sections[key]}
                </button>
              ))}
            </nav>
            <h2>{sections[section]}</h2>
            {error && <p role="alert">{error}</p>}
            {notice && <p role="status">{notice}</p>}
            {section === "native_plugins" ? (
              <NativePluginAdmin csrf={session.csrf} />
            ) : section === "integrations" ? (
              <IntegrationAdmin csrf={session.csrf} />
            ) : section === "coupons" ? (
              <CouponAdmin csrf={session.csrf} />
            ) : section === "tools" ? (
              <ContentTools csrf={session.csrf} />
            ) : section === "imports" ? (
              <section className="oe-admin-editor">
                <p>
                  Envie CSV ou XLSX no formato vertical ou matriz do importador
                  original.
                </p>
                <label>
                  Arquivo
                  <input
                    type="file"
                    accept=".csv,.xlsx"
                    onChange={(e) => {
                      setImportFile(e.target.files?.[0]);
                      setReport(undefined);
                    }}
                  />
                </label>
                <div className="oe-admin-actions">
                  <button
                    className="button"
                    disabled={!importFile || busy}
                    onClick={() => importCourses(false)}
                  >
                    Analisar arquivo
                  </button>
                  {report && (
                    <button
                      className="button"
                      disabled={busy}
                      onClick={() => importCourses(true)}
                    >
                      Aplicar importação
                    </button>
                  )}
                </div>
                {report && <pre>{JSON.stringify(report, null, 2)}</pre>}
              </section>
            ) : (
              <>
                {["testimonials", "masters", "pages", "courses"].includes(
                  section,
                ) && (
                  <button
                    className="button"
                    onClick={() =>
                      setEditing(
                        section === "masters"
                          ? { status: "neutral", authorized: false }
                          : { status: "draft", position: 0 },
                      )
                    }
                  >
                    Adicionar{" "}
                    {section === "masters"
                      ? "máster"
                      : section === "pages"
                        ? "página"
                        : section === "courses"
                          ? "produto"
                          : "depoimento"}
                  </button>
                )}
                {editing && (
                  <form className="oe-admin-editor" onSubmit={save}>
                    <h3>
                      Editar{" "}
                      {section === "pages"
                        ? "página"
                        : section === "courses"
                          ? "produto"
                          : section === "testimonials"
                            ? "depoimento"
                            : "máster"}
                    </h3>
                    {!editing.id &&
                      section === "pages" &&
                      field("path", "Caminho (ex.: /nova-pagina/)")}
                    {!editing.id &&
                      section === "courses" &&
                      field("slug", "Slug (ex.: novo-produto)")}
                    {["pages", "courses"].includes(section) && (
                      <>
                        {field("title", "Título")}
                        {field("status", "Publicação", "select", statuses)}
                      </>
                    )}
                    {section === "pages" && (
                      <>
                        {editing.layout ? (
                          <p>
                            Esta página usa um template do tema original. A
                            alteração abaixo edita apenas o conteúdo editorial;
                            textos fixos do template exigem revisão no código.
                          </p>
                        ) : null}
                        {field("content", "Conteúdo HTML", "textarea")}
                      </>
                    )}
                    {section === "courses" && (
                      <>
                        {field("description", "Descrição HTML", "textarea")}
                        {field("excerpt", "Resumo HTML", "textarea")}
                        {field("hours", "Carga horária", "number")}
                        {field(
                          "price",
                          "Preço atual (R$); vazio mantém sem compra",
                          "number",
                        )}
                        {field("regular_price", "Preço regular (R$)", "number")}
                      </>
                    )}
                    {section === "testimonials" && (
                      <>
                        {field("name", "Nome")}
                        {field("description", "Descrição", "textarea")}
                        {field(
                          "accessible_description",
                          "Descrição acessível",
                          "textarea",
                        )}
                        {field("video_url", "URL do vídeo")}
                        {field("image", "URL da imagem")}
                        {field("position", "Posição", "number")}
                        {field("status", "Publicação", "select", statuses)}
                      </>
                    )}
                    {section === "masters" && (
                      <>
                        {field(
                          "uf",
                          "Estado",
                          "select",
                          Object.fromEntries(
                            "AC AL AP AM BA CE DF ES GO MA MT MS MG PA PB PR PE PI RJ RN RS RO RR SC SP SE TO"
                              .split(" ")
                              .map((v) => [v, v]),
                          ),
                        )}
                        {field("status", "Situação", "select", {
                          neutral: "Neutro",
                          assigned: "Máster designado",
                        })}
                        {field(
                          "authorized",
                          "Divulgação autorizada",
                          "checkbox",
                        )}
                        {field("name", "Nome")}
                        {field("age", "Idade", "number")}
                        {field("city", "Cidade")}
                        {field("email", "E-mail", "email")}
                        {field("phone", "Telefone")}
                      </>
                    )}
                    <div className="oe-admin-actions">
                      <button className="button" disabled={busy}>
                        Salvar
                      </button>
                      <button
                        className="button button--ghost"
                        type="button"
                        onClick={() => setEditing(undefined)}
                      >
                        Cancelar
                      </button>
                    </div>
                  </form>
                )}
                {editing?.id && ["pages", "courses"].includes(section) ? (
                  <MetadataEditor
                    key={String(editing.id)}
                    id={Number(editing.id)}
                    kind={section as "pages" | "courses"}
                    seo={(editing.seo || {}) as Record<string, string>}
                    csrf={session.csrf}
                  />
                ) : null}
                {busy ? (
                  <p role="status">Carregando…</p>
                ) : rows.length ? (
                  <div className="oe-admin-scroll">
                    <table className="oe-admin-table">
                      <thead>
                        <tr>
                          <th>Identificação</th>
                          <th>Situação</th>
                          <th>Detalhes</th>
                          <th>Ações</th>
                        </tr>
                      </thead>
                      <tbody>
                        {rows.map((row, index) => (
                          <tr key={String(row.id || row.uf || index)}>
                            <td>
                              {String(
                                row.title || row.name || row.uf || "#" + row.id,
                              )}
                            </td>
                            <td>{String(row.status || "")}</td>
                            <td>
                              {section === "leads" ? (
                                <details>
                                  <summary>
                                    {String(row.form_type)} —{" "}
                                    {String(row.created_at)}
                                  </summary>
                                  <dl>
                                    {Object.entries(
                                      (row.data as Row) || {},
                                    ).map(([k, v]) => (
                                      <div key={k}>
                                        <dt>{k}</dt>
                                        <dd>{String(v)}</dd>
                                      </div>
                                    ))}
                                  </dl>
                                </details>
                              ) : section === "orders" ? (
                                <details>
                                  <summary>{money(String(row.total))}</summary>
                                  <pre>
                                    {JSON.stringify(
                                      {
                                        billing: row.billing,
                                        items: row.items,
                                      },
                                      null,
                                      2,
                                    )}
                                  </pre>
                                </details>
                              ) : section === "jobs" ? (
                                String(row.kind) +
                                " — " +
                                String(row.attempts) +
                                " tentativa(s)"
                              ) : (
                                String(row.path || row.slug || "")
                              )}
                            </td>
                            <td>
                              {[
                                "pages",
                                "courses",
                                "testimonials",
                                "masters",
                              ].includes(section) ? (
                                <button
                                  className="button button--ghost"
                                  onClick={() => setEditing(row)}
                                >
                                  Editar
                                </button>
                              ) : section === "leads" ? (
                                <select
                                  aria-label={
                                    "Situação da solicitação " + row.id
                                  }
                                  value={String(row.status)}
                                  onChange={async (e) => {
                                    try {
                                      await mutate("leads/" + row.id, "PATCH", {
                                        status: e.target.value,
                                      });
                                      setRefresh((v) => v + 1);
                                    } catch (error) {
                                      setError((error as Error).message);
                                    }
                                  }}
                                >
                                  {Object.entries({
                                    novo: "Novo",
                                    migrado: "Migrado",
                                    em_atendimento: "Em atendimento",
                                    concluido: "Concluído",
                                    arquivado: "Arquivado",
                                  }).map(([key, label]) => (
                                    <option
                                      key={key}
                                      value={key}
                                      disabled={key === "migrado"}
                                    >
                                      {label}
                                    </option>
                                  ))}
                                </select>
                              ) : section === "orders" ? (
                                <OrderActions
                                  id={Number(row.id)}
                                  csrf={session.csrf}
                                  onChange={() => setRefresh((v) => v + 1)}
                                />
                              ) : section === "jobs" &&
                                ["running", "needs_review"].includes(
                                  String(row.status),
                                ) ? (
                                <JobResolution
                                  id={Number(row.id)}
                                  csrf={session.csrf}
                                  onChange={() => setRefresh((v) => v + 1)}
                                />
                              ) : null}
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                ) : (
                  <p>Nenhum registro encontrado.</p>
                )}
                {["courses", "leads", "orders"].includes(section) && (
                  <div className="oe-admin-actions">
                    <button
                      className="button button--ghost"
                      disabled={page === 1 || busy}
                      onClick={() => setPage((v) => v - 1)}
                    >
                      Anterior
                    </button>
                    <span>
                      Página {page} · {total} registros
                    </span>
                    <button
                      className="button button--ghost"
                      disabled={
                        page * (section === "courses" ? 50 : 25) >= total ||
                        busy
                      }
                      onClick={() => setPage((v) => v + 1)}
                    >
                      Próxima
                    </button>
                  </div>
                )}
              </>
            )}
          </>
        )}
      </div>
    </main>
  );
}
