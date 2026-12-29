import { useEffect, useId, useRef, useState } from "react";
import type { FormEvent } from "react";
import { api, ApiError } from "../services/api";
import type { FormContract, FormProps, Site } from "../types";

import { whatsappUrl as buildWhatsappUrl, WHATSAPP_NOTE } from "../services/whatsapp";

export function LeadForm({ config, site }: { config: FormProps; site: Site }) {
  const id = useId();
  const requestId = useRef("");
  const notice = useRef<HTMLDivElement>(null);
  const [contract, setContract] = useState<FormContract>();
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [whatsappUrl, setWhatsappUrl] = useState("");
  const [busy, setBusy] = useState(false);
  const [invalid, setInvalid] = useState<string[]>([]);
  useEffect(() => {
    let active = true;
    api<FormContract>("/forms/" + config.type)
      .then((data) => { if (active) setContract(data); })
      .catch((e) => { if (active) setError(e.message); });
    return () => { active = false; };
  }, [config.type]);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!contract || busy) return;
    const form = event.currentTarget;
    const data = new FormData(form);
    if (data.get("consent") !== "1") {
      setError("Para enviar, confirme a autorização de contato e a Política de Privacidade.");
      setInvalid(["consent"]);
      return;
    }
    setBusy(true); setError(""); setSuccess(""); setWhatsappUrl(""); setInvalid([]);
    requestId.current ||= crypto.randomUUID();
    const fields: Record<string, string> = { ...config.hidden_fields };
    for (const key of Object.keys(contract.fields))
      fields[key] = String(data.get(key) ?? config.hidden_fields?.[key] ?? "");
    try {
      const result = await api<{ message: string; protocol?: number }>("/leads/" + config.type, {
        method: "POST",
        body: JSON.stringify({
          request_id: requestId.current,
          csrf: contract.csrf,
          consent: data.get("consent") === "1",
          company_website: String(data.get("company_website") || ""),
          source: location.pathname,
          fields,
        }),
      });
      setSuccess(result.message);
      const labels = Object.fromEntries(Object.entries(contract.fields).map(([k,v])=>[k,v.label]));
      const url = buildWhatsappUrl(config.title || config.type.replaceAll("_"," "), fields, result.protocol, labels);
      setWhatsappUrl(url);
      window.open(url, "_blank", "noopener,noreferrer");
      form.reset(); requestId.current = "";
    } catch (e) {
      if (e instanceof ApiError) {
        setError(e.message); setInvalid(e.fields.map((v) => v.field));
        if (e.status === 403) api<FormContract>("/forms/" + config.type).then(setContract).catch(() => {});
      } else setError("Não foi possível enviar. Tente novamente.");
    } finally {
      setBusy(false);
      setTimeout(() => notice.current?.focus(), 0);
    }
  }

  const fields = config.fields || Object.entries(contract?.fields || {}).map(([name, value]) => ({ ...value, name }));
  return (
    <form className={"lead-form" + (config.compact ? " lead-form--compact" : "")} onSubmit={submit} noValidate>
      {config.title && <h3 className="lead-form__title">{config.title}</h3>}
      {config.description && <p className="lead-form__description">{config.description}</p>}
      <div className="form-honeypot" aria-hidden="true">
        <label htmlFor={id + "website"}>Não preencha este campo</label>
        <input id={id + "website"} name="company_website" tabIndex={-1} autoComplete="off" />
      </div>
      <div className="lead-form__grid">
        {fields.map((field) => {
          const name = field.name!; const rule = contract?.fields[name];
          const type = field.type || rule?.type || "text"; const fieldId = id + name;
          const common = { id: fieldId, name, required: field.required ?? rule?.required, "aria-invalid": invalid.includes(name) || undefined, placeholder: field.placeholder, autoComplete: field.autocomplete || rule?.autocomplete || "off" };
          return (
            <div key={name} className={"form-field" + (field.full || type === "textarea" ? " form-field--full" : "")}>
              <label htmlFor={fieldId}>{field.label}{common.required && <span aria-hidden="true"> *</span>}</label>
              {type === "textarea" ? <textarea {...common} rows={4} maxLength={rule?.max} /> :
               type === "select" ? <select {...common} defaultValue=""><option value="">Selecione</option>{Object.entries(field.options || rule?.options || {}).map(([value, label]) => <option key={value} value={value}>{label}</option>)}</select> :
               <input {...common} type={type} min={field.min ?? rule?.min_value} max={type === "number" ? (field.max ?? rule?.max_value) : undefined} maxLength={type !== "number" ? rule?.max : undefined} />}
            </div>
          );
        })}
      </div>
      <label className="form-consent">
        <input type="checkbox" name="consent" value="1" aria-invalid={invalid.includes("consent") || undefined} aria-describedby={invalid.includes("consent") ? id + "consent-error" : undefined} />
        <span>Autorizo o contato da Opportunity EAD e concordo com a <a href={site.privacy_url}>Política de Privacidade</a>.</span>
      </label>
      {invalid.includes("consent") && <p id={id + "consent-error"} className="lead-notice lead-notice--error" role="alert">Confirme a autorização para enviar o formulário.</p>}
      <div ref={notice} tabIndex={-1} role={error ? "alert" : "status"}>
        {error && <p className="lead-notice lead-notice--error">{error}</p>}
        {success && <p className="lead-notice lead-notice--success">{success}</p>}
        {whatsappUrl && <p><a className="button button--primary" href={whatsappUrl} target="_blank" rel="noopener noreferrer">Confirmar no WhatsApp da equipe</a><br /><small>{WHATSAPP_NOTE}</small></p>}
        {success && ["representative", "franchisee", "master_franchisee"].includes(config.type) && (
          <p><a className="button button--primary" href="/agendar-atendimento/">Agendar atendimento</a></p>
        )}
      </div>
      <button className="button button--primary lead-form__submit" type="submit" disabled={busy || !contract}>
        {busy ? "Enviando…" : config.submit_label || "Enviar solicitação"}<span aria-hidden="true"> →</span>
      </button>
    </form>
  );
}
