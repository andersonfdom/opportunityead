import { useEffect } from "react";

const WHATSAPP =
  "https://wa.me/5511938769218?text=" +
  encodeURIComponent(
    "Olá! Quero falar com uma pessoa da equipe Opportunity, pode me ajudar?",
  );

const replacements: [RegExp, string][] = [
  [/Oportunity/g, "Opportunity"],
  [/Catálago/g, "Catálogo"],
  [/Cresça com a Opportunity/g, "Empreenda com a Opportunity"],
  [/nossos produtos/gi, "Modalidades de aprendizado"],
  [/Para Cada Necessidade/gi, "Escolha como você vai estudar"],
  [/Para cada Necessidade/g, "Escolha como você vai estudar"],
  [/valorizem/g, "valorizam"],
  [
    /disciplina com metas e prazos e estejam/g,
    "disciplina com metas, prazos e estejam",
  ],
  [
    /Certificado de formação educacional válido e reconhecido em todo território nacional\.?/g,
    "Certificado de formação educacional válido e reconhecido em todo o território nacional.",
  ],
  [
    /Qualidade e excelência com condições imperdíveis\.?/g,
    "Qualidade e excelência com condições imperdíveis.",
  ],
  [
    /Uma equipe capacitada vai acompanhar você do início ao fim\.?/g,
    "Uma equipe capacitada vai acompanhar você do início ao fim.",
  ],
  [
    /Uma plataforma moderna, intuitiva e segura para você aprender com objetividade e aproveitamento\.?/g,
    "Uma plataforma moderna, intuitiva e segura para você aprender com objetividade e aproveitamento.",
  ],
  [/QUALIDADE CONFIANCA RESULTADO PROPOSITO/g, "QUALIDADE · CONFIANÇA · RESULTADO · PROPÓSITO"],
  [/Acessibilidade-Quando/g, "Acessibilidade — quando"],
];

function section(id: string, html: string) {
  if (document.getElementById(id)) return;
  const main = document.querySelector("main") || document.body;
  const el = document.createElement("section");
  el.id = id;
  el.className = "container section-space oe-client-correction";
  el.innerHTML = html;
  main.prepend(el);
}

export function ClientCorrections({ path }: { path: string }) {
  useEffect(() => {
    const apply = () => {
      const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
      const nodes: Text[] = [];
      while (walker.nextNode()) nodes.push(walker.currentNode as Text);
      for (const node of nodes) {
        let value = node.nodeValue || "";
        for (const [pattern, replacement] of replacements)
          value = value.replace(pattern, replacement);
        if (path.includes("representante"))
          value = value.replace(/R\$\s?100(?:[.,]00)?/g, "R$ 300,00");
        if (path.includes("franqueado") && !path.includes("master"))
          value = value.replace(/R\$\s?500(?:[.,]00)?/g, "R$ 1.000,00");
        node.nodeValue = value;
      }
      document.querySelectorAll("p,li,div").forEach((el) => {
        const text = el.textContent || "";
        if (
          text.includes("ordem de cobrança dessa taxa") ||
          text.includes("fluxo transacional dependem de validação")
        )
          el.remove();
      });
      document.querySelectorAll<HTMLAnchorElement>("a[href]").forEach((a) => {
        const text = (a.textContent || "").trim().toLowerCase();
        const href = a.getAttribute("href") || "";
        if (text.includes("agendar atendimento") || href.includes("#agendamento"))
          a.href = "/agendar-atendimento/";
        else if (text.includes("chamada de vídeo") || text.includes("chamada de video"))
          a.href = "/chamada-de-video/";
        else if (
          text.includes("fale conosco") ||
          href.includes("wa.me") ||
          href.includes("api.whatsapp.com")
        ) {
          a.href = WHATSAPP;
          a.target = "_blank";
          a.rel = "noopener noreferrer";
        }
      });
      if (path.includes("diferenciais")) {
        document.querySelectorAll("h1,h2,h3").forEach((h) => {
          if ((h.textContent || "").trim().toLowerCase() === "nossos diferenciais") {
            const block = h.closest("section,div");
            if (block && (block.textContent || "").length < 500) block.remove();
            else h.remove();
          }
        });
        document.querySelectorAll("h3,h4").forEach((h) => {
          (h as HTMLElement).style.textTransform = "uppercase";
        });
      }
      if (path === "/institucional/")
        section(
          "oe-institucional-cliente",
          `<p class="eyebrow">Institucional</p><h2>Missão e visão</h2>
           <p>Criar novas possibilidades de aprendizado e participar da escrita de uma história vencedora através do ensino a distância combinando tecnologia, flexibilidade e qualidade.</p>
           <p>Nossa trajetória é sustentada por três pilares:</p>
           <ol><li>Democratizar o acesso à educação</li><li>Construir um relacionamento genuíno com cada aluno</li><li>Cultivar a confiança em cada etapa dessa jornada</li></ol>
           <p>Mais do que formar profissionais, existimos para inspirar pessoas a acreditarem no próprio potencial e transformarem o futuro por meio da educação.</p>
           <h3>Valores</h3><ul>
           <li><strong>Presteza —</strong> atender no tempo adequado e ir além do óbvio.</li>
           <li><strong>Cortesia —</strong> boa educação, respeito e simpatia.</li>
           <li><strong>Segurança —</strong> garantir que não haverá dano ao cliente.</li>
           <li><strong>Acessibilidade —</strong> quando o cliente precisar de suporte da equipe, o acesso será fácil e rápido.</li></ul>`,
        );
      if (path === "/" || path.includes("diferenciais"))
        section(
          "oe-slogan-cliente",
          `<h2>O seu futuro começa com uma escolha, escolha a Opportunity EAD. Conhecimento que transforma!</h2>
           <p><strong>QUALIDADE · CONFIANÇA · RESULTADO · PROPÓSITO</strong></p>`,
        );
      if (path.includes("master"))
        section(
          "oe-master-cliente",
          `<p class="eyebrow">Empreenda com a Opportunity</p>
           <h2>Seja um master franqueado Opportunity</h2>
           <p>O master franqueado representa a Opportunity EAD em sua região, desenvolve parceiros, acompanha representantes e franqueados e ajuda mais pessoas a estudarem com flexibilidade, qualidade e suporte próximo.</p>
           <p>Buscamos pessoas com perfil empreendedor, disciplina com metas, prazos e compromisso com um atendimento humano, transparente e responsável.</p>
           <p>No mapa, nome, telefone e demais informações de cada master serão exibidos assim que forem informados e autorizados pela Opportunity EAD.</p>
           <p><a class="button button--primary" href="/agendar-atendimento/">Agendar atendimento</a></p>`,
        );
      if (document.body.textContent?.includes("Pagamento confirmado"))
        section(
          "oe-pos-compra",
          `<h2>Como começar a estudar</h2><ol>
           <li>Confira o e-mail usado na compra, inclusive spam e lixo eletrônico.</li>
           <li>Abra a mensagem de acesso da plataforma de treinamento e crie ou confirme sua senha.</li>
           <li>Entre com o mesmo e-mail da compra e acesse seus cursos.</li>
           <li>Não recebeu o acesso? Fale com a equipe no WhatsApp <a href="${WHATSAPP}">(11) 93876-9218</a> ou pelo e-mail <a href="mailto:contato@opportunityead.com">contato@opportunityead.com</a>.</li></ol>`,
        );
    };
    apply();
    const timer = window.setTimeout(apply, 600);
    return () => window.clearTimeout(timer);
  }, [path]);
  return null;
}
