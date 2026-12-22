import { LeadForm } from "../components/LeadForm";
import type { Site } from "../types";

export function SchedulingPage({
  site,
  kind,
}: {
  site: Site;
  kind: "scheduling_request" | "video_call";
}) {
  const video = kind === "video_call";
  return (
    <main id="conteudo" className="site-main page-main">
      <header className="page-hero">
        <div className="container container--narrow">
          <p className="eyebrow">Opportunity EAD</p>
          <h1>{video ? "Chamada de vídeo" : "Agendar atendimento"}</h1>
          <p>
            Preencha os dados. A solicitação fica registrada, é enviada para
            contato@opportunityead.com e, ao concluir, o WhatsApp da equipe
            abre com a mensagem pronta para você confirmar o envio.
          </p>
        </div>
      </header>
      <div className="container container--narrow section-space">
        <LeadForm
          site={site}
          config={{
            type: kind,
            title: video
              ? "Solicitar chamada de vídeo"
              : "Solicitar atendimento",
            description:
              "Informe o melhor dia e horário. Nossa equipe confirmará o atendimento com você.",
            submit_label: video
              ? "Enviar e abrir WhatsApp"
              : "Agendar e abrir WhatsApp",
          }}
        />
      </div>
    </main>
  );
}
