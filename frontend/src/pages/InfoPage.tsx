import type { Site } from "../types";
import { LeadForm } from "../components/LeadForm";
import { MasterMap } from "../components/MasterMap";

export const INFO_PATHS = [
  "/nossos-diferenciais/",
  "/diferenciais/",
  "/seja-representante/",
  "/seja-um-representante/",
  "/seja-franqueado/",
  "/seja-um-franqueado/",
  "/seja-master-franqueado/",
  "/masteres-franqueados/",
  "/master-franqueado/",
];

const WHATSAPP =
  "https://wa.me/5511938769218?text=" +
  encodeURIComponent(
    "Olá! Vim do site Opportunity EAD e quero falar com a equipe, pode me ajudar?",
  );

function Ctas() {
  return (
    <p>
      <a className="button button--primary" href="/agendar-atendimento/">
        Agendar atendimento
      </a>{" "}
      <a
        className="button button--outline"
        href={WHATSAPP}
        target="_blank"
        rel="noopener noreferrer"
      >
        Falar no WhatsApp (11) 93876-9218
      </a>
    </p>
  );
}

export function InfoPage({ path, site }: { path: string; site: Site }) {
  const kind = path.includes("master")
    ? "master"
    : path.includes("representante")
      ? "representative"
      : path.includes("franqueado")
        ? "franchisee"
        : "differentials";
  const titles = {
    differentials: "Nossos diferenciais",
    representative: "Seja um representante Opportunity",
    franchisee: "Seja um franqueado Opportunity",
    master: "Seja um master franqueado Opportunity",
  } as const;
  return (
    <main id="conteudo" className="site-main page-main">
      <header className="page-hero">
        <div className="container container--narrow">
          <p className="eyebrow">
            {kind === "differentials"
              ? "Opportunity EAD"
              : "Empreenda com a Opportunity"}
          </p>
          <h1>{titles[kind]}</h1>
        </div>
      </header>
      <div className="container container--narrow entry-content section-space">
        {kind === "differentials" && (
          <>
            <p>
              <strong>
                O seu futuro começa com uma escolha, escolha a Opportunity
                EAD. Conhecimento que transforma!
              </strong>
            </p>
            <p>
              <strong>
                QUALIDADE · CONFIANÇA · RESULTADO · PROPÓSITO
              </strong>
            </p>
            <h2>Por que estudar com a Opportunity EAD</h2>
            <ul>
              <li>
                <strong>Flexibilidade:</strong> estude a distância, no seu
                ritmo, de onde estiver.
              </li>
              <li>
                <strong>Acompanhamento humano:</strong> uma equipe capacitada
                acompanha você do início ao fim.
              </li>
              <li>
                <strong>Plataforma moderna:</strong> ambiente intuitivo e
                seguro para aprender com objetividade e aproveitamento.
              </li>
              <li>
                <strong>Certificado:</strong> certificado de formação
                educacional válido e reconhecido em todo o território
                nacional, conforme os critérios de conclusão de cada curso.
              </li>
              <li>
                <strong>Pagamento facilitado:</strong> Pix ou cartão, com
                orientação clara do próximo passo logo após a confirmação.
              </li>
            </ul>
            <p>
              Confira as modalidades, os pacotes de aprendizado e fale com a
              equipe para escolher a melhor composição para o seu objetivo.
            </p>
            <p>
              <a className="button button--primary" href="/cursos/">
                Ver produtos
              </a>
            </p>
            <Ctas />
          </>
        )}
        {kind === "representative" && (
          <>
            <p>
              O representante Opportunity apresenta os cursos e pacotes de
              aprendizado na sua região, com acompanhamento próximo de quem
              quer estudar e mudar de vida.
            </p>
            <p>
              Buscamos pessoas com perfil empreendedor, disciplina com metas,
              prazos e compromisso com um atendimento humano, transparente e
              responsável.
            </p>
            <p>
              A taxa de representante é de <strong>R$ 300,00</strong>. Antes
              de qualquer pagamento, nossa equipe explica condições,
              responsabilidades e próximos passos no atendimento.
            </p>
            <Ctas />
            <LeadForm
              site={site}
              config={{
                type: "representative",
                title: "Quero ser representante",
                description:
                  "Preencha seus dados. Você recebe a confirmação por e-mail e pode confirmar no WhatsApp da equipe.",
                submit_label: "Enviar solicitação",
              }}
            />
          </>
        )}
        {kind === "franchisee" && (
          <>
            <p>
              O franqueado Opportunity desenvolve a marca na sua cidade,
              atendendo alunos e parceiros com suporte da equipe e uma
              plataforma moderna de ensino a distância.
            </p>
            <p>
              Buscamos pessoas com perfil empreendedor, disciplina com metas,
              prazos e compromisso com um atendimento humano, transparente e
              responsável.
            </p>
            <p>
              A taxa de franqueado é de <strong>R$ 1.000,00</strong>. Antes
              de qualquer pagamento, nossa equipe explica condições,
              responsabilidades e próximos passos no atendimento.
            </p>
            <Ctas />
            <LeadForm
              site={site}
              config={{
                type: "franchisee",
                title: "Quero ser franqueado",
                description:
                  "Preencha seus dados. Você recebe a confirmação por e-mail e pode confirmar no WhatsApp da equipe.",
                submit_label: "Enviar solicitação",
              }}
            />
          </>
        )}
        {kind === "master" && (
          <>
            <p>
              O master franqueado representa a Opportunity EAD em sua
              região, desenvolve parceiros, acompanha representantes e
              franqueados e ajuda mais pessoas a estudarem com
              flexibilidade, qualidade e suporte próximo.
            </p>
            <p>
              Buscamos pessoas com perfil empreendedor, disciplina com metas,
              prazos e compromisso com um atendimento humano, transparente e
              responsável.
            </p>
            <p>
              Condições e valores do master franqueado são apresentados pela
              equipe no atendimento, antes de qualquer compromisso. No mapa,
              nome, telefone e demais informações de cada master serão
              exibidos assim que forem informados e autorizados pela
              Opportunity EAD.
            </p>
            <Ctas />
            <MasterMap />
            <LeadForm
              site={site}
              config={{
                type: "master_franchisee",
                title: "Quero ser master franqueado",
                description:
                  "Preencha seus dados. Você recebe a confirmação por e-mail e pode confirmar no WhatsApp da equipe.",
                submit_label: "Enviar solicitação",
              }}
            />
          </>
        )}
      </div>
    </main>
  );
}
