import { useEffect, useState } from "react";
import type { Site } from "../types";
import { LeadForm } from "../components/LeadForm";

export interface Company {
  legal_name: string; trade_name?: string; cnpj: string; address: string; email: string;
  phone?: string; certificate_issuer: string; complete: boolean;
}
export const COMPANY: Company = {
  legal_name: "DPR SERVICOS EMPRESARIAIS LTDA",
  trade_name: "OPPORTUNITY PROFISSIONALIZANTE EAD",
  cnpj: "50.964.835/0001-30",
  address: "Rua Leonardo de Fassio, 97, Jardim Santa Helena, São Paulo/SP, CEP 04.785-020",
  email: "contato@opportunityead.com",
  phone: "(11) 93876-9218",
  certificate_issuer: "",
  complete: true,
};
export const TRUST_PATHS = ["/contato/","/privacidade/","/politica-de-privacidade/","/termos/","/termos-de-uso/","/cancelamento-e-reembolso/","/certificado/"];
export function useCompany() {
  const [company, setCompany] = useState<Company>(COMPANY);
  useEffect(() => {
    fetch("/api/company")
      .then(r => r.ok ? r.json() : null)
      .then(data => {
        if (data) setCompany({
          ...COMPANY,
          ...Object.fromEntries(Object.entries(data).filter(([, v]) => v)),
          trade_name: data.trade_name || COMPANY.trade_name,
          phone: data.phone || COMPANY.phone,
          complete: true,
        });
      })
      .catch(() => setCompany(COMPANY));
  }, []);
  return company;
}
function CompanyBlock({ company }: { company: Company }) {
  return <address className="oe-company-block">
    <strong>{company.trade_name || "OPPORTUNITY PROFISSIONALIZANTE EAD"}</strong><br/>
    {company.legal_name}<br/>
    CNPJ: {company.cnpj}<br/>
    {company.address}<br/>
    WhatsApp: <a href="https://wa.me/5511938769218" target="_blank" rel="noopener noreferrer">{company.phone || "(11) 93876-9218"}</a><br/>
    E-mail: <a href={`mailto:${company.email}`}>{company.email}</a>
  </address>;
}
export function TrustFooter() {
  const company = useCompany();
  return <footer className="oe-legal-footer">
    <div className="container oe-legal-footer__inner">
      <CompanyBlock company={company} />
      <nav aria-label="Informações legais">
        <a href="/contato/">Contato</a><a href="/privacidade/">Privacidade</a>
        <a href="/termos/">Termos de uso</a><a href="/cancelamento-e-reembolso/">Cancelamento e reembolso</a>
        <a href="/certificado/">Certificado</a>
      </nav>
    </div>
  </footer>;
}

export function SiteFooter({ site }: { site: Site }) {
  const company = useCompany();
  const year = new Date().getFullYear();
  return <footer className="oe-footer">
    <div className="container oe-footer__grid">
      <div>
        <div className="oe-footer__brand">
          {site.logo && <img className="oe-footer__logo" src={site.logo} alt="" width="64" height="64" />}
          <div>
            <div className="oe-footer__name">OPPORTUNITY EAD</div>
            <div className="oe-footer__tagline">Conhecimento que transforma!</div>
          </div>
        </div>
        <p className="oe-footer__about">Cursos profissionalizantes com matrícula assistida, acompanhamento da equipe e próximo passo claro após o pagamento.</p>
      </div>
      <nav aria-label="Navegação do rodapé">
        <h3>Navegação</h3>
        <ul className="oe-footer__links">
          <li><a href="/institucional/">Institucional</a></li>
          <li><a href="/cursos/">Produtos</a></li>
          <li><a href="/nossos-diferenciais/">Nossos diferenciais</a></li>
          <li><a href="/seja-representante/">Seja um representante</a></li>
          <li><a href="/seja-franqueado/">Seja um franqueado</a></li>
          <li><a href="/seja-master-franqueado/">Master franqueado</a></li>
        </ul>
      </nav>
      <nav aria-label="Informações legais">
        <h3>Informações</h3>
        <ul className="oe-footer__links">
          <li><a href="/contato/">Contato</a></li>
          <li><a href="/privacidade/">Política de Privacidade</a></li>
          <li><a href="/termos/">Termos de Uso</a></li>
          <li><a href="/cancelamento-e-reembolso/">Cancelamento e Reembolso</a></li>
          <li><a href="/certificado/">Certificado</a></li>
          <li><a href="/login/">Área do aluno</a></li>
        </ul>
      </nav>
      <div>
        <h3>Empresa e contato</h3>
        <address className="oe-footer__legal">
          <strong>{company.trade_name || "OPPORTUNITY PROFISSIONALIZANTE EAD"}</strong>
          <span>{company.legal_name}</span>
          <span>CNPJ: {company.cnpj}</span>
          <span>{company.address}</span>
        </address>
        <p className="oe-footer__contact">
          <a href="https://wa.me/5511938769218" target="_blank" rel="noopener noreferrer">WhatsApp: {company.phone || "(11) 93876-9218"}</a>
          <a href={`mailto:${company.email}`}>{company.email}</a>
        </p>
      </div>
    </div>
    <div className="oe-footer__bottom">
      <div className="container oe-footer__bottom-inner">
        <p>© {year} OPPORTUNITY PROFISSIONALIZANTE EAD. Todos os direitos reservados.</p>
        <nav aria-label="Links legais rápidos">
          <a href="/privacidade/">Privacidade</a>
          <a href="/termos/">Termos</a>
          <a href="/cancelamento-e-reembolso/">Reembolso</a>
          <a href="/certificado/">Certificado</a>
        </nav>
      </div>
    </div>
  </footer>;
}

export function TrustPage({ path, site }: { path: string; site: Site }) {
  const company = useCompany();
  const titles: Record<string,string> = {"/contato/":"Contato","/privacidade/":"Política de Privacidade","/politica-de-privacidade/":"Política de Privacidade","/termos/":"Termos de Uso","/termos-de-uso/":"Termos de Uso","/cancelamento-e-reembolso/":"Cancelamento e Reembolso","/certificado/":"Certificado"};
  return <main id="conteudo" className="site-main page-main oe-trust-page"><div className="container container--narrow entry-content oe-trust-card" style={{padding:"2rem 1rem"}}>
    <h1>{titles[path] || "Informações"}</h1>
    <CompanyBlock company={company} />
    {path === "/contato/" && <>
      <p>Fale com a equipe pelos canais oficiais:</p>
      <ul>
        <li>E-mail: <a href="mailto:contato@opportunityead.com">contato@opportunityead.com</a></li>
        <li>WhatsApp: <a href="https://wa.me/5511938769218?text=Ol%C3%A1!%20Vim%20da%20p%C3%A1gina%20de%20contato%20e%20quero%20falar%20com%20a%20equipe%20Opportunity." target="_blank" rel="noopener noreferrer">(11) 93876-9218</a></li>
        <li>Endereço: Rua Leonardo de Fassio, 97, Jardim Santa Helena, São Paulo/SP, CEP 04.785-020</li>
      </ul>
      <p>Ou envie o formulário abaixo. Você recebe a confirmação por e-mail, com protocolo, e pode confirmar no WhatsApp da equipe. Guarde o comprovante e o número do pedido em qualquer solicitação.</p>
      <LeadForm site={site} config={{ type: "contact", title: "Enviar mensagem", submit_label: "Enviar mensagem" }} />
    </>}
    {path.includes("privacidade") && <><p>A responsável pelo tratamento dos dados é {company.legal_name}, CNPJ {company.cnpj}, nome fantasia {company.trade_name}, com endereço em {company.address}. Coletamos apenas dados necessários para matrícula, acesso ao curso, pagamento, suporte e obrigações legais. Não vendemos dados pessoais. Você pode solicitar acesso, correção ou exclusão dos seus dados pelo e-mail contato@opportunityead.com ou pelo WhatsApp (11) 93876-9218, respeitadas as retenções legais.</p><p>Pagamentos são processados por provedor de pagamento; dados completos de cartão não devem ser enviados por e-mail ou mensagem.</p></>}
    {path.includes("termos") && <><p>Estes termos se aplicam aos serviços oferecidos por {company.legal_name}, CNPJ {company.cnpj}, nome fantasia {company.trade_name}, com endereço em {company.address}. Ao comprar, você recebe acesso pessoal e intransferível ao conteúdo contratado pelo prazo informado na página do curso. É proibido compartilhar login, copiar ou redistribuir o material.</p><p>Preço, carga horária, prazo de acesso e condições do certificado devem ser conferidos na página do curso antes da compra. Dúvidas: contato@opportunityead.com ou WhatsApp (11) 93876-9218.</p></>}
    {path.includes("cancelamento") && <><p>Compras feitas fora do estabelecimento comercial podem ser canceladas em até 7 dias corridos do recebimento/acesso, conforme o Código de Defesa do Consumidor, pelo e-mail contato@opportunityead.com ou WhatsApp (11) 93876-9218, informando nome, CPF do comprador, curso e número do pedido. Empresa: {company.legal_name}, CNPJ {company.cnpj}, {company.address}.</p><p>Após a solicitação válida, o acesso é encerrado e o reembolso é feito pelo mesmo meio de pagamento, nos prazos do provedor/banco. Pedidos fora desse prazo serão analisados conforme a oferta contratada e a legislação aplicável.</p></>}
    {path === "/certificado/" && <><p>{company.certificate_issuer ? <>Certificado emitido por: <strong>{company.certificate_issuer}</strong>.</> : "Antes de comprar, confirme com a equipe quem emite o certificado, a carga horária, os critérios de conclusão e como validar o certificado."}</p><p>Empresa responsável pela oferta: {company.legal_name}, CNPJ {company.cnpj}, nome fantasia {company.trade_name}. Confira na página de cada curso se há certificado, carga horária e requisitos de conclusão antes da compra. Dúvidas: contato@opportunityead.com ou WhatsApp (11) 93876-9218.</p></>}
  </div></main>;
}
