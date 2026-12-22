import { useEffect, useRef, useState } from "react";
import type { FormEvent } from "react";
import { api, apiBase } from "../services/api";
import { whatsappUrl, WHATSAPP_NOTE } from "../services/whatsapp";
export interface AgendaEvent {
  id: number;
  title: string;
  calendar_slug: string;
  slug: string;
  duration: number;
  timezone: string;
  range_days: number;
  notice_minutes: number;
  csrf: string;
}
interface Reservation {
  id: number;
  status: string;
  name: string;
  email?: string;
  phone?: string;
  event: AgendaEvent;
  start_at: string;
  end_at: string;
  access_token: string;
}
export function BookingPage({
  events,
  search,
}: {
  events?: AgendaEvent[];
  search: string;
}) {
  const [event, setEvent] = useState(events?.[0]),
    [day, setDay] = useState(""),
    [slots, setSlots] = useState<string[]>([]),
    [selected, setSelected] = useState(""),
    [reservation, setReservation] = useState<Reservation>(),
    [error, setError] = useState(""),
    [busy, setBusy] = useState(false), [whatsapp, setWhatsapp] = useState(""),
    [reschedule, setReschedule] = useState(false);
  const request = useRef("");
  useEffect(() => {
    const query = new URLSearchParams(search);
    const id = query.get("booking_id"),
      token = query.get("token");
    if (id && token)
      api<Reservation>("/booking/bookings/" + id, {
        headers: { "X-Booking-Token": token },
      })
        .then((r) => {
          setReservation(r);
          setEvent(r.event);
        })
        .catch((e) => setError(e.message));
  }, [search]);
  useEffect(() => {
    setSelected("");
    setSlots([]);
    if (!event || !day) return;
    const controller = new AbortController();
    api<{ slots: string[] }>(
      "/booking/events/" + event.id + "/slots?day=" + day,
      { signal: controller.signal },
    )
      .then((r) => setSlots(r.slots))
      .catch((e) => {
        if (!controller.signal.aborted) setError(e.message);
      });
    return () => controller.abort();
  }, [event, day]);
  function label(value: string) {
    return new Date(value).toLocaleString("pt-BR", {
      timeZone: event?.timezone,
      day: "2-digit",
      month: "2-digit",
      year: "numeric",
      hour: "2-digit",
      minute: "2-digit",
    });
  }
  async function submit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    if (!event) return;
    setBusy(true);
    setError("");
    request.current ||= crypto.randomUUID();
    const formData = Object.fromEntries(new FormData(e.currentTarget));
    try {
      let result: Reservation;
      if (reservation) {
        result = await api("/booking/bookings/" + reservation.id, {
          method: "PATCH",
          headers: { "X-Booking-Token": reservation.access_token },
          body: JSON.stringify({ action: "reschedule", start_at: selected }),
        });
      } else {
        result = await api("/booking/events/" + event.id + "/bookings", {
          method: "POST",
          body: JSON.stringify({
            ...Object.fromEntries(
              [...new FormData(e.currentTarget)].filter(
                ([key]) => key !== "slot",
              ),
            ),
            start_at: selected,
            request_id: request.current,
            csrf: event.csrf,
          }),
        });
      }
      setReservation(result);
      const url=whatsappUrl(event.title,{Nome:result.name,"E-mail":result.email||formData.email,"Telefone / WhatsApp":result.phone||formData.phone,Atendimento:event.title,"Data e horário":label(result.start_at),Status:result.status},result.id);
      setWhatsapp(url); window.open(url,"_blank","noopener,noreferrer");
      setReschedule(false);
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  async function cancel() {
    if (!reservation) return;
    setBusy(true);
    setError("");
    try {
      const result = await api<Reservation>("/booking/bookings/" + reservation.id, {
          method: "PATCH",
          headers: { "X-Booking-Token": reservation.access_token },
          body: JSON.stringify({ action: "cancel" }),
        });
      setReservation(result);
      const url=whatsappUrl("cancelamento de agendamento",{Nome:result.name,"E-mail":result.email,"Telefone / WhatsApp":result.phone,"Data e horário":label(result.start_at),Status:result.status},result.id);
      setWhatsapp(url); window.open(url,"_blank","noopener,noreferrer");
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  async function calendar() {
    if (!reservation) return;
    try {
      const response = await fetch(
        apiBase + "/booking/bookings/" + reservation.id + "/calendar",
        {
          credentials: "include",
          headers: { "X-Booking-Token": reservation.access_token },
          signal: AbortSignal.timeout(20000),
        },
      );
      if (!response.ok) throw Error("Não foi possível baixar o calendário.");
      const url = URL.createObjectURL(await response.blob());
      const link = document.createElement("a");
      link.href = url;
      link.download = "opportunity-agendamento.ics";
      link.click();
      URL.revokeObjectURL(url);
    } catch (e) {
      setError((e as Error).message);
    }
  }
  return (
    <main id="conteudo" className="site-main page-main">
      <link rel="stylesheet" href="/theme/fluent-booking-public.css" />
      <div className="container container--narrow section-space">
        <h1>{event?.title || "Agendamento"}</h1>
        {error && (
          <p role="alert" className="fcal_error_message">
            {error}
          </p>
        )}
        {events && events.length > 1 && (
          <label>
            Atendimento
            <select
              value={event?.id}
              onChange={(e) =>
                setEvent(events.find((v) => v.id === Number(e.target.value)))
              }
            >
              {events.map((v) => (
                <option value={v.id} key={v.id}>
                  {v.title}
                </option>
              ))}
            </select>
          </label>
        )}
        {event && (
          <p>
            {event.duration} minutos · {event.timezone} · Atendimento por
            telefone
          </p>
        )}
        {reservation && !reschedule ? (
          <section className="fcal_booking_confirmed">
            <h2>
              {reservation.status === "cancelled"
                ? "Agendamento cancelado"
                : "Agendamento confirmado"}
            </h2>
            <p>{label(reservation.start_at)}</p>
            <p>Enviamos a confirmação para o seu e-mail e os dados para contato@opportunityead.com.</p>
            {whatsapp && <p><a className="fcal_btn fcal_btn_primary" href={whatsapp} target="_blank" rel="noopener noreferrer">Confirmar no WhatsApp da equipe</a><br /><small>{WHATSAPP_NOTE}</small></p>}
            {reservation.status === "scheduled" && (
              <div className="fcal_form_actions">
                <button className="fcal_btn" onClick={calendar}>
                  Adicionar ao calendário
                </button>
                <button
                  className="fcal_btn"
                  disabled={busy}
                  onClick={() => setReschedule(true)}
                >
                  Remarcar
                </button>
                <details>
                  <summary>Cancelar agendamento</summary>
                  <p>Deseja cancelar este atendimento?</p>
                  <button className="fcal_btn" disabled={busy} onClick={cancel}>
                    Confirmar cancelamento
                  </button>
                </details>
              </div>
            )}
          </section>
        ) : (
          event && (
            <form className="lead-form" onSubmit={submit}>
              <label>
                Data
                <input
                  type="date"
                  required
                  value={day}
                  onChange={(e) => setDay(e.target.value)}
                />
              </label>
              {day && (
                <fieldset>
                  <legend>Horários disponíveis</legend>
                  {slots.length ? (
                    slots.map((s) => (
                      <label key={s}>
                        <input
                          type="radio"
                          name="slot"
                          checked={selected === s}
                          onChange={() => setSelected(s)}
                          required
                        />
                        {new Date(s).toLocaleTimeString("pt-BR", {
                          timeZone: event.timezone,
                          hour: "2-digit",
                          minute: "2-digit",
                        })}
                      </label>
                    ))
                  ) : (
                    <p>Nenhum horário disponível nesta data.</p>
                  )}
                </fieldset>
              )}
              {!reservation && (
                <>
                  <label>
                    Nome
                    <input name="name" required maxLength={120} />
                  </label>
                  <label>
                    E-mail
                    <input name="email" type="email" required maxLength={190} />
                  </label>
                  <label>
                    Telefone
                    <input
                      name="phone"
                      type="tel"
                      required
                      minLength={8}
                      maxLength={30}
                    />
                  </label>
                  <div className="form-honeypot" aria-hidden="true">
                    <input name="company_website" tabIndex={-1} />
                  </div>
                </>
              )}
              <button
                className="fcal_btn fcal_btn_primary"
                disabled={!selected || busy}
              >
                {reservation ? "Confirmar remarcação" : "Agendar atendimento"}
              </button>
              {reservation && (
                <button type="button" onClick={() => setReschedule(false)}>
                  Voltar
                </button>
              )}
            </form>
          )
        )}
      </div>
    </main>
  );
}
