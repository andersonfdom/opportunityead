import { useEffect, useState } from "react";
import { api } from "../services/api";
const positions: Record<string, [number, number, string]> = {
  AC: [12, 56, "Acre"],
  AL: [78, 56, "Alagoas"],
  AP: [50, 16, "Amapá"],
  AM: [22, 28, "Amazonas"],
  BA: [72, 48, "Bahia"],
  CE: [76, 34, "Ceará"],
  DF: [58, 53, "Distrito Federal"],
  ES: [71, 63, "Espírito Santo"],
  GO: [55, 57, "Goiás"],
  MA: [68, 34, "Maranhão"],
  MT: [45, 56, "Mato Grosso"],
  MS: [50, 68, "Mato Grosso do Sul"],
  MG: [63, 62, "Minas Gerais"],
  PA: [52, 31, "Pará"],
  PB: [81, 40, "Paraíba"],
  PR: [56, 77, "Paraná"],
  PE: [79, 44, "Pernambuco"],
  PI: [71, 39, "Piauí"],
  RJ: [67, 67, "Rio de Janeiro"],
  RN: [83, 35, "Rio Grande do Norte"],
  RS: [54, 89, "Rio Grande do Sul"],
  RO: [25, 55, "Rondônia"],
  RR: [34, 12, "Roraima"],
  SC: [58, 83, "Santa Catarina"],
  SP: [60, 72, "São Paulo"],
  SE: [77, 52, "Sergipe"],
  TO: [60, 44, "Tocantins"],
};
interface Master {
  uf: string;
  status: string;
  data: Record<string, string>;
}
export function MasterMap() {
  const [uf, setUf] = useState("AC");
  const [records, setRecords] = useState<Master[]>([]);
  const [error, setError] = useState("");
  useEffect(() => {
    api<Master[]>("/masters")
      .then(setRecords)
      .catch((e) => setError(e.message));
  }, []);
  const item = records.find((v) => v.uf === uf);
  return (
    <section
      className="section-space master-map"
      aria-labelledby="master-map-title"
    >
      <div className="container">
        <h2 id="master-map-title">Mapa Opportunity do Brasil</h2>
        <div className="master-map__layout">
          <div
            className="master-map__graphic"
            role="group"
            aria-label="Mapa por UF"
          >
            <svg viewBox="0 0 100 100" aria-labelledby="master-map-caption">
              <title id="master-map-caption">Mapa interativo por UF</title>
              <rect
                x="1"
                y="1"
                width="98"
                height="98"
                rx="6"
                className="master-map__frame"
              />
              {Object.entries(positions).map(([key, [x, y]]) => (
                <g
                  key={key}
                  className={
                    "master-point master-point--" +
                    (records.find((v) => v.uf === key)?.status || "neutral")
                  }
                  tabIndex={0}
                  role="button"
                  aria-label={key}
                  aria-pressed={uf === key}
                  onClick={() => setUf(key)}
                  onKeyDown={(e) => {
                    if (["Enter", " "].includes(e.key)) {
                      e.preventDefault();
                      setUf(key);
                    }
                  }}
                >
                  <circle cx={x} cy={y} r="3.4" />
                  <text x={x} y={y + 0.8} textAnchor="middle">
                    {key}
                  </text>
                </g>
              ))}
            </svg>
          </div>
          <div className="master-map__details">
            <label htmlFor="master-state-select">
              Alternativa acessível (lista de UFs)
            </label>
            <select
              id="master-state-select"
              value={uf}
              onChange={(e) => setUf(e.target.value)}
            >
              {Object.entries(positions).map(([key, v]) => (
                <option value={key} key={key}>
                  {key} - {v[2]}
                </option>
              ))}
            </select>
            <article className="master-state-card" aria-live="polite">
              <h3>
                {positions[uf][2]} ({uf})
              </h3>
              {error ? (
                <p role="alert">{error}</p>
              ) : item?.status === "assigned" && item.data.name ? (
                <>
                  {Object.entries({
                    name: "Nome",
                    age: "Idade",
                    city: "Cidade",
                    email: "E-mail",
                    phone: "Telefone comercial",
                  }).map(
                    ([key, label]) =>
                      item.data[key] && (
                        <p key={key}>
                          <strong>{label}: </strong>
                          {key === "email" ? (
                            <a href={"mailto:" + item.data[key]}>
                              {item.data[key]}
                            </a>
                          ) : (
                            item.data[key]
                          )}
                        </p>
                      ),
                  )}
                </>
              ) : (
                <p>Sem responsável publicado no momento.</p>
              )}
            </article>
          </div>
        </div>
      </div>
    </section>
  );
}
