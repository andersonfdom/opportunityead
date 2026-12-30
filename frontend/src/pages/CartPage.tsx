import { useEffect, useState } from "react";
import { api, money } from "../services/api";
import type { Cart } from "../types";
export function CartPage() {
  const [cart, setCart] = useState<Cart>();
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [coupon, setCoupon] = useState("");
  useEffect(() => {
    api<Cart>("/cart")
      .then(setCart)
      .catch((e) => setError(e.message));
  }, []);
  async function change(id: number, quantity: number) {
    setBusy(true);
    setError("");
    try {
      setCart(
        await api<Cart>("/cart/items", {
          method: "PUT",
          body: JSON.stringify({ course_id: id, quantity }),
        }),
      );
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
          <h1>Carrinho</h1>
        </div>
      </header>
      <div className="container container--narrow entry-content woocommerce">
        {error && (
          <p role="alert" className="woocommerce-error">
            {error}
          </p>
        )}
        {!cart ? (
          error ? <p><button className="button" onClick={() => location.reload()}>Tentar novamente</button>{" "}<a className="button" href="/produtos/">Ver produtos</a></p>
          : <p role="status">Carregando carrinho…</p>
        ) : !cart.items.length ? (
          <>
            <p className="cart-empty woocommerce-info">
              Seu carrinho está vazio.
            </p>
            <a className="button" href="/produtos/">
              Ver produtos
            </a>
          </>
        ) : (
          <>
            <table className="shop_table shop_table_responsive cart oe-cart-table">
              <thead>
                <tr>
                  <th>Produto</th>
                  <th>Preço</th>
                  <th>Quantidade</th>
                  <th>Subtotal</th>
                  <th>
                    <span className="screen-reader-text">Remover</span>
                  </th>
                </tr>
              </thead>
              <tbody>
                {cart.items.map((item) => (
                  <tr key={item.course_id}>
                    <td data-title="Produto">
                      <a href={"/produto/" + item.slug + "/"}>{item.title}</a>
                    </td>
                    <td data-title="Preço">{money(item.unit_price)}</td>
                    <td data-title="Quantidade">
                      <label
                        className="screen-reader-text"
                        htmlFor={"qty-" + item.course_id}
                      >
                        Quantidade de {item.title}
                      </label>
                      <input
                        id={"qty-" + item.course_id}
                        aria-label={"Quantidade de " + item.title}
                        type="number"
                        min="1"
                        max="100"
                        defaultValue={item.quantity}
                        key={item.course_id + "-" + item.quantity}
                        disabled={busy}
                        onBlur={(e) => { const q = Math.max(1, Math.min(100, Number(e.target.value) || item.quantity)); if (q !== item.quantity) change(item.course_id, q); }}
                        onKeyDown={(e) => { if (e.key === "Enter") (e.target as HTMLInputElement).blur(); }}
                      />
                    </td>
                    <td data-title="Subtotal">{money(item.subtotal)}</td>
                    <td data-title="Ações">
                      <button
                        type="button"
                        disabled={busy}
                        aria-label={"Remover " + item.title}
                        onClick={() => change(item.course_id, 0)}
                      >
                        ×
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
            <form
              className="coupon"
              onSubmit={async (e) => {
                e.preventDefault();
                setError("");
                setBusy(true);
                try {
                  setCart(
                    await api<Cart>("/cart/coupons", {
                      method: "POST",
                      body: JSON.stringify({ code: coupon }),
                    }),
                  );
                  setCoupon("");
                } catch (error) {
                  setError((error as Error).message);
                } finally {
                  setBusy(false);
                }
              }}
            >
              <label htmlFor="coupon-code">Código do cupom</label>
              <input
                id="coupon-code"
                value={coupon}
                onChange={(e) => setCoupon(e.target.value)}
                required
                maxLength={100}
              />
              <button className="button" disabled={busy}>
                Aplicar cupom
              </button>
            </form>
            {cart.coupon_errors.map((error) => (
              <p role="alert" key={error}>
                {error}
              </p>
            ))}
            <div className="cart_totals">
              <h2>Total no carrinho</h2>
              <p>Subtotal: {money(cart.subtotal)}</p>
              {cart.coupons.map((item) => (
                <p key={item.code}>
                  Cupom {item.code}: −{money(item.amount)}{" "}
                  <button
                    className="oe-text-button"
                    disabled={busy}
                    onClick={async () => {
                      setBusy(true);
                      try {
                        setCart(
                          await api<Cart>(
                            "/cart/coupons/" + encodeURIComponent(item.code),
                            { method: "DELETE" },
                          ),
                        );
                      } catch (error) {
                        setError((error as Error).message);
                      } finally {
                        setBusy(false);
                      }
                    }}
                  >
                    Remover
                  </button>
                </p>
              ))}
              <p>
                <strong>Total: {money(cart.total)}</strong>
              </p>
              <a className="button button--outline" href="/produtos/">Continuar comprando</a>{" "}
              <a className="checkout-button button" href="/finalizar-compra/">
                Continuar para a finalização de compra
              </a>
            </div>
          </>
        )}
      </div>
    </main>
  );
}
