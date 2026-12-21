import { useEffect, useState } from "react";
import type { FormEvent } from "react";
import { api } from "../services/api";
import { NativeForm } from "./NativeForm";
import { FormDefinitionEditor } from "./FormDefinitionEditor";
import { ScheduleEditor } from "./ScheduleEditor";
import type { Schedule } from "./ScheduleEditor";
import type { NativeContract } from "./NativeForm";
import type { AgendaEvent } from "../pages/BookingPage";
type EventSettings = AgendaEvent & {
  enabled: boolean;
  capacity: number;
  schedule: Schedule;
};
interface Submission {
  id: number;
  fields: Record<string, string>;
  status: string;
  created_at: string;
}
interface BookingRow {
  id: number;
  start_at: string;
  name: string;
  email: string;
  phone: string;
  status: string;
}
export function NativePluginAdmin({ csrf }: { csrf: string }) {
  const [schedules, setSchedules] = useState<Record<number, Schedule>>({});
  const [definitions, setDefinitions] = useState<
    Record<number, NativeContract["definition"]>
  >({});
  const [forms, setForms] = useState<NativeContract[]>([]),
    [events, setEvents] = useState<EventSettings[]>([]),
    [bookings, setBookings] = useState<BookingRow[]>([]),
    [selected, setSelected] = useState<NativeContract>(),
    [submissions, setSubmissions] = useState<Submission[]>([]),
    [error, setError] = useState(""),
    [notice, setNotice] = useState(""),
    [refresh, setRefresh] = useState(0),
    [page, setPage] = useState(1);
  const headers = { "X-CSRF-Token": csrf };
  useEffect(() => {
    const controller = new AbortController();
    Promise.all([
      api<NativeContract[]>("/admin/native-forms", {
        signal: controller.signal,
      }),
      api<EventSettings[]>("/admin/booking/events", {
        signal: controller.signal,
      }),
      api<BookingRow[]>("/admin/booking/bookings?page=" + page, {
        signal: controller.signal,
      }),
    ])
      .then(([f, e, b]) => {
        setForms(f);
        setEvents(e);
        setBookings(b);
      })
      .catch((e) => {
        if (!controller.signal.aborted) setError(e.message);
      });
    return () => controller.abort();
  }, [refresh, page]);
  useEffect(() => {
    setSubmissions([]);
    if (!selected) return;
    const controller = new AbortController();
    api<Submission[]>(
      "/admin/native-forms/" + selected.id + "/submissions?page=" + page,
      { signal: controller.signal },
    )
      .then(setSubmissions)
      .catch((e) => {
        if (!controller.signal.aborted) setError(e.message);
      });
    return () => controller.abort();
  }, [selected, page, refresh]);
  async function saveForm(form: NativeContract, e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const data = new FormData(e.currentTarget);
    try {
      await api("/admin/native-forms/" + form.id, {
        method: "PUT",
        headers,
        body: JSON.stringify({
          title: data.get("title"),
          enabled: data.get("enabled") === "on",
          definition: definitions[form.id] || form.definition,
        }),
      });
      setNotice("Formulário atualizado.");
      setRefresh((v) => v + 1);
    } catch (e) {
      setError((e as Error).message);
    }
  }
  async function saveEvent(
    event: EventSettings,
    e: FormEvent<HTMLFormElement>,
  ) {
    e.preventDefault();
    const data = Object.fromEntries(new FormData(e.currentTarget));
    try {
      await api("/admin/booking/events/" + event.id, {
        method: "PUT",
        headers,
        body: JSON.stringify({
          ...data,
          enabled: data.enabled === "on",
          duration: Number(data.duration),
          notice_minutes: Number(data.notice_minutes),
          range_days: Number(data.range_days),
          capacity: Number(data.capacity),
          ...(schedules[event.id] || event.schedule),
        }),
      });
      setNotice("Agenda atualizada.");
      setRefresh((v) => v + 1);
    } catch (e) {
      setError((e as Error).message);
    }
  }
  return (
    <section>
      {error && <p role="alert">{error}</p>}
      {notice && <p role="status">{notice}</p>}
      <h3>Formulários preservados</h3>
      {forms.map((f) => (
        <details key={f.id}>
          <summary>
            {f.title} — {f.enabled ? "Ativo" : "Inativo"}
          </summary>
          <form className="oe-admin-editor" onSubmit={(e) => saveForm(f, e)}>
            <label>
              Título
              <input name="title" defaultValue={f.title} required />
            </label>
            <label>
              <input
                type="checkbox"
                name="enabled"
                defaultChecked={f.enabled}
              />
              Habilitar formulário
            </label>
            <FormDefinitionEditor
              value={definitions[f.id] || f.definition}
              onChange={(value) =>
                setDefinitions((previous) => ({ ...previous, [f.id]: value }))
              }
            />
            <button className="button">Salvar</button>
          </form>
          <p>
            Incorporar ao conteúdo:{" "}
            <code>{'[fluentform id="' + f.id + '"]'}</code>
          </p>
          <NativeForm
            id={f.id}
            preview={{ ...f, definition: definitions[f.id] || f.definition }}
          />
          <button
            className="button"
            onClick={() => {
              setSelected(f);
              setPage(1);
            }}
          >
            Ver envios
          </button>
        </details>
      ))}
      {selected && (
        <section>
          <h3>Envios: {selected.title}</h3>
          {submissions.length ? (
            submissions.map((r) => (
              <article key={r.id}>
                <p>
                  #{r.id} · {r.created_at}
                </p>
                <dl>
                  {Object.entries(r.fields).map(([k, v]) => (
                    <div key={k}>
                      <dt>{k}</dt>
                      <dd>{v}</dd>
                    </div>
                  ))}
                </dl>
                <label>
                  Status
                  <select
                    value={r.status}
                    onChange={async (e) => {
                      try {
                        await api("/admin/native-form-submissions/" + r.id, {
                          method: "PATCH",
                          headers,
                          body: JSON.stringify({ status: e.target.value }),
                        });
                        setRefresh((v) => v + 1);
                      } catch (e) {
                        setError((e as Error).message);
                      }
                    }}
                  >
                    {["unread", "read", "spam", "archived"].map((v) => (
                      <option key={v}>{v}</option>
                    ))}
                  </select>
                </label>
              </article>
            ))
          ) : (
            <p>Nenhum envio nesta página.</p>
          )}
        </section>
      )}
      <h3>Agenda preservada</h3>
      {events.map((e) => (
        <details key={e.id}>
          <summary>
            {e.title} — {e.enabled ? "Ativa" : "Inativa"}
          </summary>
          <form className="oe-admin-editor" onSubmit={(v) => saveEvent(e, v)}>
            <label>
              Título
              <input name="title" defaultValue={e.title} required />
            </label>
            <label>
              <input
                name="enabled"
                type="checkbox"
                defaultChecked={e.enabled}
              />
              Habilitar agenda
            </label>
            {[
              ["timezone", "Fuso horário"],
              ["duration", "Duração em minutos"],
              ["notice_minutes", "Antecedência mínima em minutos"],
              ["range_days", "Dias disponíveis no futuro"],
              ["capacity", "Vagas por horário"],
            ].map(([key, label]) => (
              <label key={key}>
                {label}
                <input
                  name={key}
                  defaultValue={String(e[key as keyof EventSettings])}
                  type={key === "timezone" ? "text" : "number"}
                  required
                />
              </label>
            ))}
            <ScheduleEditor
              value={schedules[e.id] || e.schedule}
              onChange={(value) =>
                setSchedules((previous) => ({ ...previous, [e.id]: value }))
              }
            />
            <button className="button">Salvar agenda</button>
          </form>
          {e.enabled && (
            <a
              href={
                "/?fluent-booking=calendar&host=" +
                encodeURIComponent(e.calendar_slug) +
                "&event=" +
                encodeURIComponent(e.slug)
              }
            >
              Abrir agenda
            </a>
          )}
        </details>
      ))}
      <h3>Agendamentos</h3>
      {bookings.length ? (
        <table className="oe-admin-table">
          <thead>
            <tr>
              <th>Horário UTC</th>
              <th>Participante</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            {bookings.map((b) => (
              <tr key={b.id}>
                <td>{b.start_at}</td>
                <td>
                  {b.name}
                  <br />
                  {b.email}
                  <br />
                  {b.phone}
                </td>
                <td>
                  {b.status}
                  {b.status === "scheduled" && (
                    <details>
                      <summary>Cancelar</summary>
                      <button
                        onClick={async () => {
                          try {
                            await api("/admin/booking/bookings/" + b.id, {
                              method: "PATCH",
                              headers,
                              body: JSON.stringify({ action: "cancel" }),
                            });
                            setRefresh((v) => v + 1);
                          } catch (e) {
                            setError((e as Error).message);
                          }
                        }}
                      >
                        Confirmar cancelamento
                      </button>
                    </details>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      ) : (
        <p>Nenhum agendamento nesta página.</p>
      )}
      <nav aria-label="Paginação dos registros">
        <button disabled={page === 1} onClick={() => setPage((v) => v - 1)}>
          Anterior
        </button>
        <span> Página {page} </span>
        <button
          disabled={bookings.length < 50 && submissions.length < 50}
          onClick={() => setPage((v) => v + 1)}
        >
          Próxima
        </button>
      </nav>
    </section>
  );
}
