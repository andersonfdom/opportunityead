import { useEffect, useState } from "react";
import type { Site } from "../types";
import { LeadForm } from "../components/LeadForm";

export interface Company {
  legal_name: string; cnpj: string; address: string; email: string;
  certificate_issuer: string; complete: boolean;
}
export const TRUST_PATHS = ["/contato/","/privacidade/","/politica-de-privacidade/","/termos/","/termos-de-uso/","/cancelamento-e-reembolso/","/certificado/"];
export function useCompany() {
  const [company, setCompany] = useState<Company | null>(null);
  useEffect(() => { fetch("/api/company").then(r => r.ok ? r.json() : null).then(setCompany).catch(() => setCompany(null)); }, []);
  return company;
}
function CompanyBlock({ company }: { company: Company | null }) {
  if (!company || !company.complete)
    return <p>Informações da empresa em atualização. Antes de comprar, confirme razão social, CNPJ, endereço e e-mail pelos canais oficiais desta página.</p>;
  return <address>
    <strong>{company.legal_name}</strong><br/>CNPJ: {company.cnpj}<br/>{company.address}<br/>
    <a href={`mailto:${company.email}`}>{company.email}</a>
  </address>;
}
export function TrustFooter() {
  const company = useCompany();
  return <footer className="container" style={{padding:"2rem 1rem",borderTop:"1px solid #ddd"}}>
    <CompanyBlock company={company} />
    <nav aria-label="Informações legais" style={{display:"flex",gap:"1rem",flexWrap:"wrap"}}>
      <a href="/contato/">Contato</a><a href="/privacidade/">Privacidade</a>
      <a href="/termos/">Termos de uso</a><a href="/cancelamento-e-reembolso/">Cancelamento e reembolso</a>
      <a href="/certificado/">Certificado</a>
    </nav>
  </footer>;
}
export function TrustPage({ path, site }: { path: string; site: Site }) {
  const company = useCompany();
  const titles: Record<string,string> = {"/contato/":"Contato","/privacidade/":"Política de Privacidade","/politica-de-privacidade/":"Política de Privacidade","/termos/":"Termos de Uso","/termos-de-uso/":"Termos de Uso","/cancelamento-e-reembolso/":"Cancelamento e Reembolso","/certificado/":"Certificado"};
  return <main id="conteudo" className="site-main page-main"><div className="container container--narrow entry-content" style={{padding:"2rem 1rem"}}>
    <h1>{titles[path] || "Informações"}</h1>
    <CompanyBlock company={company} />
    {path === "/contato/" && <>
      <p>Fale com a equipe pelos canais oficiais:</p>
      <ul>
        <li>E-mail: <a href="mailto:contato@opportunityead.com">contato@opportunityead.com</a></li>
        <li>WhatsApp: <a href="https://wa.me/5511938769218?text=Ol%C3%A1!%20Vim%20da%20p%C3%A1gina%20de%20contato%20e%20quero%20falar%20com%20a%20equipe%20Opportunity." target="_blank" rel="noopener noreferrer">(11) 93876-9218</a></li>
      </ul>
      <p>Ou envie o formulário abaixo. Você recebe a confirmação por e-mail, com protocolo, e pode confirmar no WhatsApp da equipe. Guarde o comprovante e o número do pedido em qualquer solicitação.</p>
      <LeadForm site={site} config={{ type: "contact", title: "Enviar mensagem", submit_label: "Enviar mensagem" }} />
    </>}
    {path.includes("privacidade") && <><p>Coletamos apenas dados necessários para matrícula, acesso ao curso, pagamento, suporte e obrigações legais. Não vendemos dados pessoais. Você pode solicitar acesso, correção ou exclusão dos seus dados pelo e-mail contato@opportunityead.com, respeitadas as retenções legais.</p><p>Pagamentos são processados por provedor de pagamento; dados completos de cartão não devem ser enviados por e-mail ou mensagem.</p></>}
    {path.includes("termos") && <><p>Ao comprar, você recebe acesso pessoal e intransferível ao conteúdo contratado pelo prazo informado na página do curso. É proibido compartilhar login, copiar ou redistribuir o material.</p><p>Preço, carga horária, prazo de acesso e condições do certificado devem ser conferidos na página do curso antes da compra.</p></>}
    {path.includes("cancelamento") && <><p>Compras feitas fora do estabelecimento comercial podem ser canceladas em até 7 dias corridos do recebimento/acesso, conforme o Código de Defesa do Consumidor, pelo e-mail contato@opportunityead.com informando nome, CPF do comprador, curso e número do pedido.</p><p>Após a solicitação válida, o acesso é encerrado e o reembolso é feito pelo mesmo meio de pagamento, nos prazos do provedor/banco. Pedidos fora desse prazo serão analisados conforme a oferta contratada e a legislação aplicável.</p></>}
    {path === "/certificado/" && <><p>{company?.certificate_issuer ? <>Certificado emitido por: <strong>{company.certificate_issuer}</strong>.</> : "Informações do emissor do certificado em atualização. Antes de comprar, confirme quem emite, carga horária, critérios de conclusão e como validar o certificado."}</p><p>Confira na página de cada curso se há certificado, carga horária e requisitos de conclusão antes da compra.</p></>}
  </div></main>;
}
