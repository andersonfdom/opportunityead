import { useEffect, useState } from "react";
import type { FormEvent } from "react";
import type { User } from "../types";
import { api } from "../services/api";
import { whatsappUrl, WHATSAPP_NOTE } from "../services/whatsapp";

export function AccountDetails({
  user,
  csrf,
  onChange,
}: {
  user: User;
  csrf: string;
  onChange: (user: User) => void;
}) {
  const [billing, setBilling] = useState<Record<string, string>>({});
  const [section, setSection] = useState("");
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false); const [whatsapp,setWhatsapp]=useState("");
  useEffect(() => {
    api<{ billing: Record<string, string> }>("/account")
      .then((v) => setBilling(v.billing))
      .catch((e) => setError(e.message));
  }, []);
  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setBusy(true);
    setError("");
    setMessage("");
    const payload = Object.fromEntries(new FormData(event.currentTarget));
    try {
      const value = await api<User & { billing: Record<string, string> }>(
        section === "profile" ? "/account" : "/account/address",
        {
          method: section === "profile" ? "PATCH" : "PUT",
          headers: { "X-CSRF-Token": csrf },
          body: JSON.stringify(payload),
        },
      );
      if (section === "profile") onChange(value);
      else setBilling(value.billing);
      setMessage("Alterações salvas. Enviamos a confirmação para o seu e-mail e os dados para contato@opportunityead.com.");
      const safe=Object.fromEntries(Object.entries(payload).filter(([k])=>!k.includes("password")));
      const url=whatsappUrl(section==="profile"?"atualização de dados da conta":"atualização de endereço de faturamento",safe,user.id);
      setWhatsapp(url); window.open(url,"_blank","noopener,noreferrer");
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  return (
    <section>
      <nav className="oe-admin-actions" aria-label="Dados da conta">
        <button
          className="button button--ghost"
          onClick={() => setSection(section === "profile" ? "" : "profile")}
        >
          Detalhes da conta
        </button>
        <button
          className="button button--ghost"
          onClick={() => setSection(section === "address" ? "" : "address")}
        >
          Endereço de faturamento
        </button>
      </nav>
      {error && <p role="alert">{error}</p>}
      {message && <p role="status">{message}{whatsapp && <><br /><a className="button" href={whatsapp} target="_blank" rel="noopener noreferrer">Confirmar no WhatsApp da equipe</a><br /><small>{WHATSAPP_NOTE}</small></>}</p>}
      {section && (
        <form
          className="oe-admin-editor lead-form"
          onSubmit={submit}
          key={section}
        >
          <h2>
            {section === "profile"
              ? "Detalhes da conta"
              : "Endereço de faturamento"}
          </h2>
          {section === "profile" ? (
            <>
              <label>
                Nome
                <input
                  name="name"
                  defaultValue={user.name}
                  required
                  autoComplete="name"
                />
              </label>
              <label>
                E-mail
                <input
                  name="email"
                  type="email"
                  defaultValue={user.email}
                  required
                  autoComplete="email"
                />
              </label>
              <label>
                Senha atual
                <input
                  name="current_password"
                  type="password"
                  required
                  autoComplete="current-password"
                />
              </label>
              <label>
                Nova senha (deixe em branco para manter)
                <input
                  name="new_password"
                  type="password"
                  minLength={12}
                  autoComplete="new-password"
                />
              </label>
            </>
          ) : (
            <>
              {[
                ["first_name", "Nome"],
                ["last_name", "Sobrenome"],
                ["email", "E-mail"],
                ["phone", "Telefone"],
                ["address_1", "Endereço"],
                ["address_2", "Complemento"],
                ["number", "Número"],
                ["city", "Cidade"],
                ["state", "Estado (UF)"],
                ["postcode", "CEP (somente números)"],
              ].map(([name, label]) => (
                <label key={name}>
                  {label}
                  <input
                    name={name}
                    defaultValue={billing[name] || ""}
                    required={!["address_2", "number"].includes(name)}
                    type={name === "email" ? "email" : "text"}
                    maxLength={name === "state" ? 2 : 190}
                  />
                </label>
              ))}
            </>
          )}
          <button className="button" disabled={busy}>
            {busy ? "Salvando…" : "Salvar alterações"}
          </button>
        </form>
      )}
    </section>
  );
}
