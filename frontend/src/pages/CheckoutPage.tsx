import { useEffect, useRef, useState } from "react";
import { api, money } from "../services/api";
import { commercialContact } from "../services/contact";
import { whatsappUrl, WHATSAPP_NOTE } from "../services/whatsapp";
import type { Cart, Order, Site } from "../types";

interface PaymentConfig {
  enabled: boolean;
  public_key: string;
  sandbox: boolean;
}

interface CardData {
  token: string;
  paymentMethodId: string;
  issuerId: string;
  installments: string;
  cardholderEmail: string;
  identificationType: string;
  identificationNumber: string;
}

interface CardFormInstance {
  getCardFormData: () => CardData;
  unmount: () => void;
}

declare global {
  interface Window {
    MercadoPago?: new (
      key: string,
      options: { locale: string },
    ) => { cardForm: (options: Record<string, unknown>) => CardFormInstance };
  }
}

const ORDER_STORAGE_KEY = "opportunity-checkout-order";
const REQUEST_STORAGE_KEY = "opportunity-checkout-request";

interface StoredOrder {
  id: number;
  access_token: string;
  method: "pix" | "card";
}

function readStoredOrder(): StoredOrder | undefined {
  try {
    const value = JSON.parse(
      sessionStorage.getItem(ORDER_STORAGE_KEY) || "null",
    );
    if (
      !value ||
      !Number.isSafeInteger(value.id) ||
      value.id < 1 ||
      typeof value.access_token !== "string" ||
      !["pix", "card"].includes(value.method)
    )
      return;
    return value;
  } catch {
    return;
  }
}

function storeOrder(order: Order, method: "pix" | "card") {
  try {
    sessionStorage.setItem(
      ORDER_STORAGE_KEY,
      JSON.stringify({
        id: order.id,
        access_token: order.access_token,
        method,
      } satisfies StoredOrder),
    );
  } catch {
    return;
  }
}

function forgetStoredOrder() {
  try {
    sessionStorage.removeItem(ORDER_STORAGE_KEY);
  } catch {
    return;
  }
}

function clearCheckoutStorage() {
  try {
    sessionStorage.removeItem(ORDER_STORAGE_KEY);
    sessionStorage.removeItem(REQUEST_STORAGE_KEY);
  } catch {
    return;
  }
}

function CardFields({
  amount,
  formId,
  config,
  onReady,
  onSubmit,
}: {
  amount: string;
  formId: string;
  config: PaymentConfig;
  onReady: (ready: boolean) => void;
  onSubmit: (card: CardData) => void;
}) {
  const [error, setError] = useState("");
  const sdk = useRef<CardFormInstance | undefined>(undefined);
  const submitCallback = useRef(onSubmit);
  submitCallback.current = onSubmit;
  useEffect(() => {
    let active = true;
    let script: HTMLScriptElement | undefined;
    function setup() {
      if (!active || !window.MercadoPago) return;
      const mp = new window.MercadoPago(config.public_key, { locale: "pt-BR" });
      sdk.current = mp.cardForm({
        amount,
        iframe: true,
        form: {
          id: formId,
          cardNumber: { id: "mp-card-number" },
          expirationDate: { id: "mp-expiration" },
          securityCode: { id: "mp-security" },
          cardholderName: { id: "mp-holder" },
          issuer: { id: "mp-issuer" },
          installments: { id: "mp-installments" },
          identificationType: { id: "mp-identification-type" },
          identificationNumber: { id: "mp-identification" },
          cardholderEmail: { id: "mp-email" },
        },
        callbacks: {
          onFormMounted: (error: unknown) => {
            if (!active) return;
            if (error) {
              setError("Não foi possível carregar o pagamento por cartão.");
              onReady(false);
            } else {
              setError("");
            }
          },
          onReady: () => {
            if (active) onReady(true);
          },
          // Pedidos abaixo do mínimo do Mercado Pago (~R$ 0,50) retornam
          // parcelas vazias e o SDK falha ao ler a resposta; offerecemos 1x.
          onInstallmentsReceived: (
            error: unknown,
            data?: { payer_costs?: { installments: string }[] },
          ) => {
            if (!active) return;
            if (!error && data?.payer_costs?.length) return;
            const select = document.getElementById("mp-installments");
            select?.replaceChildren(new Option("À vista (1x)", "1"));
          },
          // O SDK chama onSubmit depois de gerar o token; o submit React ocorre antes.
          onSubmit: (event?: Event) => {
            event?.preventDefault();
            if (!active) return;
            const data = sdk.current?.getCardFormData();
            if (!data?.token) {
              setError("Confira os dados do cartão e tente novamente.");
              return;
            }
            setError("");
            submitCallback.current(data);
          },
          onError: (error: unknown, context?: string) => {
            if (!active) return;
            if (context === "onInstallmentsReceived") return;
            setError("Confira os dados do cartão e tente novamente.");
          },
        },
      });
    }
    if (window.MercadoPago) setup();
    else {
      script = document.createElement("script");
      script.src = "https://sdk.mercadopago.com/js/v2";
      script.async = true;
      script.onload = setup;
      script.onerror = () => {
        if (!active) return;
        setError("Não foi possível carregar o pagamento por cartão.");
        onReady(false);
      };
      document.head.appendChild(script);
    }
    return () => {
      active = false;
      sdk.current?.unmount();
      sdk.current = undefined;
      script?.remove();
    };
  }, [amount, config.public_key, formId, onReady]);
  return (
    <section className="oe-card-payment" aria-labelledby="card-payment-title">
      <h3 id="card-payment-title">Cartão de crédito</h3>
      <div className="lead-form__grid">
        <div className="form-field">
          <label htmlFor="mp-card-number">Número do cartão</label>
          <div className="oe-card-frame" id="mp-card-number" />
        </div>
        <div className="form-field">
          <label htmlFor="mp-expiration">Validade</label>
          <div className="oe-card-frame" id="mp-expiration" />
        </div>
        <div className="form-field">
          <label htmlFor="mp-security">Código de segurança</label>
          <div className="oe-card-frame" id="mp-security" />
        </div>
        <div className="form-field">
          <label htmlFor="mp-holder">Nome no cartão</label>
          <input id="mp-holder" required autoComplete="cc-name" />
        </div>
        <div className="form-field">
          <label htmlFor="mp-issuer">Banco emissor</label>
          <select id="mp-issuer">
            <option value="">Após digitar o número do cartão</option>
          </select>
        </div>
        <div className="form-field">
          <label htmlFor="mp-installments">Parcelas</label>
          <select id="mp-installments">
            <option value="">Após digitar o número do cartão</option>
          </select>
        </div>
        <div className="form-field">
          <label htmlFor="mp-identification-type">Documento</label>
          <select id="mp-identification-type" />
        </div>
        <div className="form-field">
          <label htmlFor="mp-identification">Número do documento</label>
          <input id="mp-identification" required />
        </div>
        <div className="form-field">
          <label htmlFor="mp-email">E-mail do titular</label>
          <input type="email" id="mp-email" required />
        </div>
      </div>
      <p className="oe-card-hint">
        Banco emissor e parcelas são carregados automaticamente pelo Mercado
        Pago depois que você digita o número do cartão.
      </p>
      {error && <p role="alert">{error}</p>}
    </section>
  );
}

function cardPayload(card: CardData) {
  return {
    method: "card",
    token: card.token,
    payment_method_id: card.paymentMethodId,
    issuer_id: card.issuerId,
    installments: Number(card.installments) || 1,
    cardholder_email: card.cardholderEmail,
    identification_type: card.identificationType,
    identification_number: card.identificationNumber,
  };
}

function CardPaymentForm({
  order,
  config,
  onPaid,
}: {
  order: Order;
  config: PaymentConfig;
  onPaid: (order: Order) => void;
}) {
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [ready, setReady] = useState(false);
  const submitting = useRef(false);
  const existingPayment = Boolean(order.payment.status);
  async function submit(card?: CardData) {
    if (submitting.current || (!existingPayment && !card?.token)) return;
    submitting.current = true;
    setBusy(true);
    setError("");
    try {
      onPaid(
        await api<Order>("/orders/" + order.id + "/payment", {
          method: "POST",
          headers: { "X-Order-Token": order.access_token },
          body: JSON.stringify(
            existingPayment ? { method: "card" } : cardPayload(card!),
          ),
        }),
      );
    } catch (error) {
      setError((error as Error).message);
    } finally {
      submitting.current = false;
      setBusy(false);
    }
  }
  return (
    <form
      id="mp-card-form"
      className="lead-form"
      onSubmit={(event) => {
        event.preventDefault();
        if (existingPayment) void submit();
      }}
    >
      {!existingPayment && (
        <CardFields
          amount={order.total}
          formId="mp-card-form"
          config={config}
          onReady={setReady}
          onSubmit={(data) => void submit(data)}
        />
      )}
      {error && <p role="alert">{error}</p>}
      <button
        type="submit"
        className="button button--primary"
        disabled={busy || (!existingPayment && !ready)}
      >
        {busy
          ? "Processando…"
          : existingPayment
            ? "Consultar pagamento"
            : "Pagar " + money(order.total)}
      </button>
    </form>
  );
}

export function CheckoutPage({ site }: { site: Site }) {
  const [cart, setCart] = useState<Cart>();
  const [config, setConfig] = useState<PaymentConfig>();
  const [order, setOrder] = useState<Order>();
  const [method, setMethod] = useState<"pix" | "card">("pix");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [cardReady, setCardReady] = useState(false); const [whatsapp,setWhatsapp]=useState("");
  const checkoutForm = useRef<HTMLFormElement>(null);
  const submitting = useRef(false);
  const requestId = useRef("");
  useEffect(() => {
    let active = true;
    const stored = readStoredOrder();
    const fromUrl = Number(
      new URLSearchParams(window.location.search).get("order"),
    );
    const recoverId =
      Number.isSafeInteger(fromUrl) && fromUrl > 0 ? fromUrl : stored?.id;
    const token = stored && stored.id === recoverId ? stored.access_token : "";
    Promise.all([
      api<Cart>("/cart"),
      api<PaymentConfig>("/checkout/config"),
      recoverId
        ? api<Order>("/orders/" + recoverId, {
            headers: token ? { "X-Order-Token": token } : {},
          }).catch((e) => e as Error)
        : Promise.resolve(undefined),
    ])
      .then(([a, b, recovered]) => {
        if (!active) return;
        setCart(a);
        setConfig(b);
        if (recovered instanceof Error) {
          if ((recovered as { status?: number }).status === 404) {
            forgetStoredOrder();
            const url = new URL(window.location.href);
            url.searchParams.delete("order");
            window.history.replaceState(
              {},
              "",
              url.pathname + url.search + url.hash,
            );
          }
          setError(
            "Não foi possível recuperar o pedido. " + recovered.message,
          );
          return;
        }
        if (!recovered) return;
        // Pedido já pago + novos itens no carrinho: iniciar uma nova compra.
        if (
          ["processing", "completed"].includes(recovered.status) &&
          a.items.length
        ) {
          clearCheckoutStorage();
          requestId.current = "";
          const url = new URL(window.location.href);
          url.searchParams.delete("order");
          window.history.replaceState(
            {},
            "",
            url.pathname + url.search + url.hash,
          );
          return;
        }
        const recoveredMethod = recovered.payment.method;
        setOrder(recovered);
        setMethod(
          recoveredMethod === "card" || recoveredMethod === "pix"
            ? recoveredMethod
            : stored && stored.id === recoverId
              ? stored.method
              : "pix",
        );
      })
      .catch((e) => {
        if (active) setError((e as Error).message);
      });
    return () => {
      active = false;
    };
  }, []);
  useEffect(() => {
    if (!order) return;
    storeOrder(order, method);
    const url = new URL(window.location.href);
    if (url.searchParams.get("order") !== String(order.id)) {
      url.searchParams.set("order", String(order.id));
      window.history.replaceState({}, "", url.pathname + url.search + url.hash);
    }
  }, [order?.id, order?.access_token, method]);
  useEffect(() => {
    if (
      !order ||
      ["processing", "completed", "failed", "cancelled", "refunded"].includes(
        order.status,
      )
    )
      return;
    const timer = setInterval(
      () =>
        api<Order>("/orders/" + order.id + "/refresh", {
          method: "POST",
          headers: { "X-Order-Token": order.access_token },
        })
          .then(setOrder)
          .catch(() => {}),
      10000,
    );
    return () => clearInterval(timer);
  }, [order?.id, order?.status]);
  useEffect(() => {
    if (!order || !["processing", "completed"].includes(order.status)) return;
    // Pedido pago: renova a idempotência para permitir uma próxima compra.
    requestId.current = "";
    try {
      sessionStorage.removeItem(REQUEST_STORAGE_KEY);
    } catch {
      return;
    }
  }, [order?.id, order?.status]);
  function resetOrder() {
    clearCheckoutStorage();
    requestId.current = "";
    setOrder(undefined);
    setError("");
    const url = new URL(window.location.href);
    url.searchParams.delete("order");
    window.history.replaceState({}, "", url.pathname + url.search + url.hash);
    api<Cart>("/cart")
      .then(setCart)
      .catch((e) => setError((e as Error).message));
  }
  async function submit(form: HTMLFormElement, card?: CardData) {
    if (submitting.current || !form.reportValidity()) return;
    submitting.current = true;
    setBusy(true);
    setError("");
    let created: Order | undefined;
    try {
      if (Number(cart?.total) !== 0 && method === "card" && !card?.token)
        throw new Error("O pagamento por cartão ainda está carregando.");
      const values = new FormData(form);
      try {
        requestId.current ||= sessionStorage.getItem(REQUEST_STORAGE_KEY) || "";
      } catch {
        requestId.current ||= "";
      }
      requestId.current ||= crypto.randomUUID();
      try {
        sessionStorage.setItem(REQUEST_STORAGE_KEY, requestId.current);
      } catch {
        // O backend continua idempotente durante esta sessão.
      }
      // O CardForm adiciona campos ocultos; envie apenas o contrato de faturamento.
      const billing = Object.fromEntries(
        fields.map(([name]) => [name, String(values.get(name) ?? "")]),
      );
      billing.cpf = String(billing.cpf).replace(/\D/g, "");
      billing.postcode = String(billing.postcode).replace(/\D/g, "");
      billing.state = billing.state.trim().toUpperCase();
      created = await api<Order>("/orders", {
        method: "POST",
        body: JSON.stringify({
          request_id: requestId.current,
          billing,
          consent: values.get("consent") === "1",
        }),
      });
      let result = created;
      if (
        Number(result.total) > 0 &&
        !["processing", "completed"].includes(result.status)
      ) {
        if (method === "pix")
          result = await api<Order>("/orders/" + result.id + "/payment", {
            method: "POST",
            headers: { "X-Order-Token": result.access_token },
            body: JSON.stringify({ method: "pix" }),
          });
        else if (card)
          result = await api<Order>("/orders/" + result.id + "/payment", {
            method: "POST",
            headers: { "X-Order-Token": result.access_token },
            body: JSON.stringify(cardPayload(card)),
          });
      }
      setOrder(result);
      const safe={Nome:`${billing.first_name} ${billing.last_name}`,"E-mail":billing.email,"Telefone / WhatsApp":billing.phone,Endereço:`${billing.address_1}, ${billing.number}`,Cidade:billing.city,Estado:billing.state,CEP:billing.postcode,Pedido:result.id,Status:result.status,Total:money(result.total),Itens:result.items.map(i=>i.title).join(", ")};
      const url=whatsappUrl("compra / pedido",safe,result.id);
      setWhatsapp(url); window.open(url,"_blank","noopener,noreferrer");
    } catch (e) {
      if (created) {
        setOrder(created);
        setError(
          "Pedido #" +
            created.id +
            " criado, mas o pagamento não foi confirmado. " +
            (e as Error).message,
        );
      } else {
        setError((e as Error).message);
      }
    } finally {
      submitting.current = false;
      setBusy(false);
    }
  }
  const fields = [
    ["first_name", "Nome", "given-name"],
    ["last_name", "Sobrenome", "family-name"],
    ["email", "E-mail", "email"],
    ["phone", "Telefone", "tel"],
    ["cpf", "CPF", "off"],
    ["postcode", "CEP", "postal-code"],
    ["address_1", "Endereço", "street-address"],
    ["number", "Número", "off"],
    ["city", "Cidade", "address-level2"],
    ["state", "Estado (UF)", "address-level1"],
  ];
  const freeOrder = cart !== undefined && Number(cart.total) === 0;
  return (
    <main id="conteudo" className="site-main page-main">
      <header className="page-hero">
        <div className="container container--narrow">
          <p className="eyebrow">Opportunity EAD</p>
          <h1>Finalização da compra</h1>
        </div>
      </header>
      <div className="container container--narrow entry-content woocommerce">
        {config?.enabled && config.sandbox && (
          <p className="woocommerce-info">
            Ambiente de teste: utilize apenas os dados de teste do Mercado Pago.
          </p>
        )}
        {error && (
          <p role="alert" className="woocommerce-error">
            {error}
          </p>
        )}
        {whatsapp && order && <p role="status">Enviamos a confirmação do pedido para o seu e-mail e os dados para contato@opportunityead.com. <a className="button" href={whatsapp} target="_blank" rel="noopener noreferrer">Confirmar no WhatsApp da equipe</a><br /><small>{WHATSAPP_NOTE}</small></p>}
        {!cart || !config ? (
          error ? <p><button className="button" onClick={() => location.reload()}>Tentar novamente</button>{" "}<a className="button" href="/carrinho/">Voltar ao carrinho</a></p>
          : <p role="status">Carregando…</p>
        ) : !order && !cart.items.length ? (
          <p>
            Seu carrinho está vazio. <a href="/produtos/">Ver produtos</a>
          </p>
        ) : !order && !config.enabled && !freeOrder ? (
          <p className="woocommerce-info">
            O pagamento está temporariamente indisponível.{" "}
            <a
              href={commercialContact(
                site,
                "/finalizar-compra/",
                "Finalização da compra",
                true,
              )}
            >
              Fale com nossa equipe
            </a>{" "}
            para receber atendimento.
          </p>
        ) : order ? (
          ["processing", "completed"].includes(order.status) ? (
            <div className="woocommerce-message">
              <h2>Pagamento confirmado. Agora é só começar.</h2>
              <p>
                Protocolo do pedido: <strong>#{order.id}</strong> · Pagamento:{" "}
                <strong>{method === "card" ? "cartão" : "Pix"}</strong> · Total:{" "}
                <strong>{money(order.total)}</strong>
              </p>
              <h3>Próximo passo</h3>
              <ol>
                <li>
                  Confira o e-mail usado na compra, inclusive spam e lixo
                  eletrônico. Enviamos a confirmação e as orientações de
                  acesso para esse e-mail, com cópia dos dados para
                  contato@opportunityead.com.
                </li>
                <li>
                  Abra a mensagem de acesso à plataforma de treinamento e
                  crie ou confirme sua senha. Entre com o mesmo e-mail da
                  compra.
                </li>
                <li>
                  Nossa equipe também entra em contato pelo WhatsApp ou e-mail
                  cadastrado para confirmar seu acesso, em até 1 dia útil.
                </li>
                <li>
                  Se não receber o acesso, clique no botão abaixo e informe o
                  protocolo #{order.id}. Não pague novamente.
                </li>
              </ol>
              <p>
                <a
                  className="button button--primary"
                  href={whatsappUrl(
                    "pós-pagamento / acesso ao curso",
                    {
                      Protocolo: order.id,
                      Pagamento: method === "card" ? "Cartão" : "Pix",
                      Status: "Pagamento confirmado",
                      Total: money(order.total),
                      Itens: order.items.map((i) => i.title).join(", "),
                    },
                    order.id,
                  )}
                  target="_blank"
                  rel="noopener noreferrer"
                >
                  Falar com a equipe no WhatsApp
                </a>{" "}
                <a className="button" href="/minha-conta/">
                  Acompanhar meu pedido
                </a>
              </p>
              <p>
                <small>
                  WhatsApp da equipe: (11) 93876-9218 · E-mail:{" "}
                  <a href="mailto:contato@opportunityead.com">
                    contato@opportunityead.com
                  </a>
                  . Guarde o protocolo #{order.id}.
                </small>
              </p>
              <button className="button" onClick={resetOrder}>
                Fazer nova compra
              </button>{" "}
              <a className="button" href="/produtos/">
                Ver produtos
              </a>
            </div>
          ) : ["failed", "cancelled", "refunded"].includes(order.status) ? (
            <section>
              <h2>Pagamento não concluído</h2>
              <p>
                Pedido #{order.id}. Confira os dados antes de iniciar outra
                tentativa.
              </p>
              <button className="button" onClick={resetOrder}>
                Iniciar novo pedido
              </button>
            </section>
          ) : method === "card" ? (
            <CardPaymentForm order={order} config={config} onPaid={setOrder} />
          ) : (
            <section>
              <h2>Pagamento via Pix</h2>
              <p>
                Pedido #{order.id} — {money(order.total)}
              </p>
              {order.payment.expires_at && (
                <p>
                  Expira em{" "}
                  {new Date(order.payment.expires_at).toLocaleString("pt-BR")}
                </p>
              )}
              {order.payment.qr_code_base64 && (
                <img
                  className="oe-pix"
                  src={"data:image/png;base64," + order.payment.qr_code_base64}
                  alt="QR Code para pagamento do pedido via Pix"
                />
              )}
              {order.payment.qr_code && (
                <>
                  <label htmlFor="pix-code">Pix Copia e Cola</label>
                  <textarea
                    id="pix-code"
                    readOnly
                    value={order.payment.qr_code}
                  />
                  <button
                    className="button"
                    type="button"
                    onClick={async () => {
                      try {
                        await navigator.clipboard.writeText(
                          order.payment.qr_code!,
                        );
                      } catch {
                        setError("Não foi possível copiar o código Pix.");
                      }
                    }}
                  >
                    Copiar código Pix
                  </button>
                </>
              )}
              <p role="status">
                Status:{" "}
                {order.status === "pending"
                  ? "Aguardando pagamento"
                  : order.status === "on-hold"
                    ? "Em análise"
                    : order.status}
              </p>
              <p>
                Depois de pagar, aguarde nesta tela: ela atualiza sozinha e
                mostra o próximo passo para acessar o curso. Você também
                receberá a confirmação por e-mail. Se o Pix já foi pago e o
                status não mudar, fale com a equipe no WhatsApp (11)
                93876-9218 informando o protocolo #{order.id}; não pague
                novamente.
              </p>
              {!order.payment.qr_code && (
                <button
                  className="button"
                  disabled={busy}
                  onClick={async () => {
                    setBusy(true);
                    setError("");
                    try {
                      setOrder(
                        await api<Order>(
                          "/orders/" +
                            order.id +
                            (order.payment_id ? "/refresh" : "/payment"),
                          {
                            method: "POST",
                            headers: { "X-Order-Token": order.access_token },
                            body: order.payment_id
                              ? undefined
                              : JSON.stringify({ method: "pix" }),
                          },
                        ),
                      );
                    } catch (e) {
                      setError((e as Error).message);
                    } finally {
                      setBusy(false);
                    }
                  }}
                >
                  {busy
                    ? "Atualizando…"
                    : order.payment_id
                      ? "Atualizar status"
                      : "Tentar pagamento novamente"}
                </button>
              )}
            </section>
          )
        ) : (
          <form
            ref={checkoutForm}
            id="checkout-form"
            className="checkout lead-form"
            onSubmit={(event) => {
              event.preventDefault();
              if (freeOrder || method === "pix")
                void submit(event.currentTarget);
            }}
          >
            <h2>Detalhes de faturamento</h2>
            <div className="lead-form__grid">
              {fields.map(([name, label, autocomplete]) => (
                <div className="form-field" key={name}>
                  <label htmlFor={"bill-" + name}>{label} *</label>
                  <input
                    id={"bill-" + name}
                    name={name}
                    autoComplete={autocomplete}
                    required
                    type={
                      name === "email"
                        ? "email"
                        : name === "phone"
                          ? "tel"
                          : "text"
                    }
                    maxLength={name === "state" ? 2 : 190}
                  />
                </div>
              ))}
            </div>
            <h2>Seu pedido</h2>
            <table className="shop_table">
              <tbody>
                {cart.items.map((item) => (
                  <tr key={item.course_id}>
                    <td>
                      {item.title} × {item.quantity}
                    </td>
                    <td>{money(item.subtotal)}</td>
                  </tr>
                ))}
                <tr>
                  <th>Subtotal</th>
                  <td>{money(cart.subtotal)}</td>
                </tr>
                {cart.coupons
                  .filter((coupon) => !coupon.invalid)
                  .map((coupon) => (
                    <tr key={coupon.code}>
                      <th>Cupom {coupon.code}</th>
                      <td>−{money(coupon.amount)}</td>
                    </tr>
                  ))}
                <tr>
                  <th>Total</th>
                  <td>
                    <strong>{money(cart.total)}</strong>
                  </td>
                </tr>
              </tbody>
            </table>
            {!freeOrder && (
              <fieldset>
                <legend>Forma de pagamento</legend>
                <label>
                  <input
                    type="radio"
                    checked={method === "pix"}
                    onChange={() => {
                      setMethod("pix");
                      setCardReady(false);
                    }}
                  />{" "}
                  Pix
                </label>
                <label>
                  <input
                    type="radio"
                    checked={method === "card"}
                    onChange={() => {
                      setMethod("card");
                      setCardReady(false);
                    }}
                  />{" "}
                  Cartão de crédito
                </label>
              </fieldset>
            )}
            {!freeOrder && method === "card" && config.public_key && (
              <CardFields
                amount={cart.total}
                formId="checkout-form"
                config={config}
                onReady={setCardReady}
                onSubmit={(data) => {
                  if (checkoutForm.current)
                    void submit(checkoutForm.current, data);
                }}
              />
            )}
            <label className="form-consent">
              <input type="checkbox" name="consent" value="1" required />
              <span>
                Li e concordo com a{" "}
                <a href="/politica-de-privacidade/">Política de Privacidade</a>.
              </span>
            </label>
            <button
              className="button"
              type="submit"
              disabled={busy || (!freeOrder && method === "card" && !cardReady)}
            >
              {busy
                ? "Processando…"
                : !freeOrder && method === "card"
                  ? "Finalizar pedido e pagar"
                  : "Finalizar pedido"}
            </button>
          </form>
        )}
      </div>
    </main>
  );
}
