import { useEffect, useState } from "react";
import type { FormEvent } from "react";
import { AccountDetails } from "../components/AccountDetails";
import { api, money } from "../services/api";
import { whatsappUrl, WHATSAPP_NOTE } from "../services/whatsapp";
import type { Order, User } from "../types";
export function AccountPage({ initialMode = "login" }: { initialMode?: string } = {}) {
  const [session, setSession] = useState<{ user: User; csrf: string } | null>(
    null,
  );
  const [orders, setOrders] = useState<Order[]>([]);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const [mode, setMode] = useState(initialMode);
  const [busy, setBusy] = useState(false); const [whatsapp,setWhatsapp]=useState("");
  useEffect(() => {
    if (new URLSearchParams(location.search).get("action") === "lostpassword")
      setMode("forgot");
    if (new URLSearchParams(location.search).has("reset")) setMode("reset");
    api<{ user: User; csrf: string }>("/auth/me")
      .then(setSession)
      .catch(() => {});
  }, []);
  useEffect(() => {
    if (session)
      api<Order[]>("/account/orders")
        .then(setOrders)
        .catch((e) => setError(e.message));
  }, [session]);
  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    setMessage("");
    setBusy(true);
    const data = Object.fromEntries(new FormData(event.currentTarget));
    try {
      if (mode === "login")
        setSession(
          await api("/auth/login", {
            method: "POST",
            body: JSON.stringify(data),
          }),
        );
      else if (mode === "register") {
        setSession(
          await api("/auth/register", {
            method: "POST",
            body: JSON.stringify(data),
          }),
        );
        setMessage("Conta criada. Você já está conectado; acompanhe seus pedidos aqui e confira também o seu e-mail.");
      }
      else if (mode === "forgot") {
        const r = await api<{ message: string }>("/auth/forgot-password", {
          method: "POST",
          body: JSON.stringify(data),
        });
        setMessage(r.message);
        const url=whatsappUrl("recuperação de senha",{"E-mail informado":String(data.email||"")});
        setWhatsapp(url); window.open(url,"_blank","noopener,noreferrer");
      } else {
        const r = await api<{ message: string }>("/auth/reset-password", {
          method: "POST",
          body: JSON.stringify({
            password: data.password,
            token: new URLSearchParams(location.search).get("reset"),
          }),
        });
        setMessage(r.message + " Enviamos a confirmação para o seu e-mail e o registro para contato@opportunityead.com.");
        const url=whatsappUrl("alteração de senha",{Ação:"Senha alterada pelo site"});
        setWhatsapp(url); window.open(url,"_blank","noopener,noreferrer");
        setMode("login");
      }
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  return (
    <main id="conteudo" className="site-main page-main">
      <header className="page-hero">
        <div className="container container--narrow">
          <p className="eyebrow">Opportunity EAD</p>
          <h1>Minha conta</h1><p>Entre com o e-mail usado na compra para acompanhar pedidos. O acesso às aulas é enviado para esse e-mail após a confirmação do pagamento.</p>
        </div>
      </header>
      <div className="container container--narrow entry-content woocommerce">
        {error && (
          <p role="alert" className="woocommerce-error">
            {error}
          </p>
        )}
        {message && (
          <p role="status" className="woocommerce-message">
            {message}{whatsapp && <><br /><a className="button" href={whatsapp} target="_blank" rel="noopener noreferrer">Confirmar no WhatsApp da equipe</a><br /><small>{WHATSAPP_NOTE}</small></>}
          </p>
        )}
        {session ? (
          <>
            <p>
              Olá, {session.user.name}.{" "}
              <button
                type="button"
                onClick={async () => {
                  await api("/auth/logout", {
                    method: "POST",
                    headers: { "X-CSRF-Token": session.csrf },
                  });
                  setSession(null);
                }}
              >
                Sair
              </button>
            </p>
            {session.user.role === "admin" && (
              <p>
                <a className="button" href="/administracao/">
                  Administrar Opportunity EAD
                </a>
              </p>
            )}
            <AccountDetails
              user={session.user}
              csrf={session.csrf}
              onChange={(user) => setSession({ ...session, user })}
            />
            <h2>Pedidos</h2>
            {orders.length ? (
              <table className="shop_table">
                <thead>
                  <tr>
                    <th>Pedido</th>
                    <th>Status</th>
                    <th>Total</th>
                  </tr>
                </thead>
                <tbody>
                  {orders.map((order) => (
                    <tr key={order.id}>
                      <td>#{order.id}</td>
                      <td>{order.status}</td>
                      <td>{money(order.total)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            ) : (
              <p>Nenhum pedido encontrado.</p>
            )}
          </>
        ) : (
          <form className="woocommerce-form login lead-form" onSubmit={submit}>
            <h2>
              {mode === "login"
                ? "Entrar"
                : mode === "register"
                  ? "Criar conta"
                  : mode === "forgot"
                    ? "Recuperar senha"
                    : "Definir nova senha"}
            </h2>
            {mode === "register" && (
              <div className="form-field">
                <label htmlFor="account-name">Nome completo *</label>
                <input id="account-name" type="text" name="name" autoComplete="name" required maxLength={120} />
              </div>
            )}
            {mode !== "reset" && (
              <div className="form-field">
                <label htmlFor="account-email">E-mail *</label>
                <input
                  id="account-email"
                  type="email"
                  name="email"
                  autoComplete="username"
                  required
                />
              </div>
            )}
            {mode !== "forgot" && (
              <div className="form-field">
                <label htmlFor="account-password">Senha *</label>
                <input
                  id="account-password"
                  name="password"
                  type="password"
                  required
                  minLength={mode === "reset" || mode === "register" ? 12 : 1}
                  autoComplete={
                    mode === "reset" || mode === "register" ? "new-password" : "current-password"
                  }
                />
              </div>
            )}
            {mode === "forgot" && <p>Informe o e-mail cadastrado. Enviaremos as instruções de recuperação para esse endereço; confira também spam e lixo eletrônico.</p>}<button className="button" type="submit" disabled={busy}>
              {busy ? "Aguarde…" : mode === "login" ? "Entrar" : mode === "register" ? "Criar conta" : "Continuar"}
            </button>
            {mode === "register" && <p>Use o mesmo e-mail da compra para acompanhar pedidos. O acesso às aulas é enviado para esse e-mail após a confirmação do pagamento; a equipe também entra em contato com o próximo passo.</p>}
            <p>
              {mode !== "register" && <><a href="/cadastro/">Criar conta</a>{" · "}</>}
              {mode === "register" && <><a href="/login/">Já tenho conta</a>{" · "}</>}
              <button
                type="button"
                className="oe-text-button"
                onClick={() => setMode(mode === "forgot" ? "login" : "forgot")}
              >
                {mode === "forgot" ? "Voltar ao login" : "Esqueci minha senha"}
              </button>
            </p>
          </form>
        )}
      </div>
    </main>
  );
}
