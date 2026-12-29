import { useEffect, useRef, useState } from "react";
import type { FormEvent } from "react";
import { api } from "../services/api";
import { whatsappUrl, WHATSAPP_NOTE } from "../services/whatsapp";
export interface NativeField {
  type: string;
  name?: string;
  label?: string;
  placeholder?: string;
  required?: boolean;
  max_length?: number;
  mask?: string;
  options?: { label: string; value: string }[];
  columns?: NativeField[][];
}
export interface NativeContract {
  id: number;
  legacy_id: number;
  title: string;
  enabled: boolean;
  csrf?: string;
  definition: {
    fields: NativeField[];
    submit_label: string;
    confirmation: string;
    hide_form: boolean;
  };
}
function hasSubmit(fields: NativeField[]): boolean {
  return fields.some(
    (field) => field.type === "submit" || field.columns?.some(hasSubmit),
  );
}
export function NativeForm({
  id,
  preview,
}: {
  id: number;
  preview?: NativeContract;
}) {
  const [form, setForm] = useState(preview),
    [error, setError] = useState(""),
    [message, setMessage] = useState(""),
    [busy, setBusy] = useState(false), [whatsapp, setWhatsapp] = useState("");
  const request = useRef("");
  useEffect(() => {
    if (preview) {
      setForm(preview);
      return;
    }
    const controller = new AbortController();
    api<NativeContract>("/native-forms/" + id, { signal: controller.signal })
      .then(setForm)
      .catch((e) => {
        if (!controller.signal.aborted) setError(e.message);
      });
    return () => controller.abort();
  }, [id, preview]);
  function fields(items: NativeField[]): React.ReactNode {
    return items.map((field, i) =>
      field.type === "columns" ? (
        <div className="ff-t-container" key={i}>
          {field.columns?.map((col, j) => (
            <div className="ff-t-cell" key={j}>
              {fields(col)}
            </div>
          ))}
        </div>
      ) : field.type === "submit" ? (
        <button
          className="ff-btn ff-btn-submit ff-btn-md"
          type="submit"
          disabled={busy || Boolean(preview)}
          key={i}
        >
          {field.label}
        </button>
      ) : (
        <div className="ff-el-group" key={field.name}>
          <div
            className={
              "ff-el-input--label " +
              (field.required ? "ff-el-is-required" : "")
            }
          >
            <label htmlFor={"native-" + id + "-" + field.name}>
              {field.label}
            </label>
          </div>
          <div className="ff-el-input--content">
            {field.type === "textarea" ? (
              <textarea
                className="ff-el-form-control"
                id={"native-" + id + "-" + field.name}
                name={field.name}
                required={field.required}
                maxLength={field.max_length}
                placeholder={field.placeholder}
                rows={4}
              />
            ) : field.type === "select" ? (
              <select
                className="ff-el-form-control"
                id={"native-" + id + "-" + field.name}
                name={field.name}
                required={field.required}
                defaultValue=""
              >
                <option value="">{field.placeholder || "Selecione"}</option>
                {field.options?.map((o) => (
                  <option value={o.value} key={o.value}>
                    {o.label}
                  </option>
                ))}
              </select>
            ) : (
              <input
                className="ff-el-form-control"
                id={"native-" + id + "-" + field.name}
                type={field.type === "email" ? "email" : "text"}
                name={field.name}
                required={field.required}
                maxLength={field.max_length}
                placeholder={field.placeholder}
                inputMode={field.mask ? "tel" : undefined}
              />
            )}
          </div>
        </div>
      ),
    );
  }
  async function submit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    if (!form || preview) return;
    setBusy(true);
    setError("");
    const raw = Object.fromEntries(new FormData(e.currentTarget));
    const company_website = raw.company_website;
    delete raw.company_website;
    request.current ||= crypto.randomUUID();
    try {
      const result = await api<{ message: string; protocol?: number; title?: string }>(
        "/native-forms/" + id + "/submissions",
        {
          method: "POST",
          body: JSON.stringify({
            request_id: request.current,
            csrf: form.csrf,
            fields: raw,
            company_website,
          }),
        },
      );
      setMessage(result.message + " Enviamos a confirmação para o seu e-mail e os dados para contato@opportunityead.com.");
      const labels: Record<string,string> = {};
      const collect=(items:NativeField[])=>items.forEach(f=>{if(f.columns)f.columns.forEach(collect);else if(f.name)labels[f.name]=f.label||f.name;});
      collect(form.definition.fields);
      const url=whatsappUrl(result.title||form.title, raw as Record<string,unknown>, result.protocol, labels);
      setWhatsapp(url); window.open(url,"_blank","noopener,noreferrer");
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  return (
    <div className="fluentform">
      <link rel="stylesheet" href="/theme/fluent-forms-public.css" />
      {error && <p role="alert">{error}</p>}
      {message && (
        <p role="status" className="ff-message-success">
          {message}{whatsapp && <><br /><a className="button button--primary" href={whatsapp} target="_blank" rel="noopener noreferrer">Confirmar no WhatsApp da equipe</a><br /><small>{WHATSAPP_NOTE}</small></>}
        </p>
      )}
      {form && !(message && form.definition.hide_form) && (
        <form className="frm-fluent-form fluent_form" onSubmit={submit} noValidate>
          {fields(form.definition.fields)}
          <div className="form-honeypot" aria-hidden="true">
            <input name="company_website" tabIndex={-1} autoComplete="off" />
          </div>
          {!hasSubmit(form.definition.fields) && (
            <button
              className="ff-btn ff-btn-submit ff-btn-md"
              type="submit"
              disabled={busy || Boolean(preview)}
            >
              {form.definition.submit_label}
            </button>
          )}
        </form>
      )}
    </div>
  );
}
