export const TEAM_WHATSAPP = "5511938769218";
const SENSITIVE = /password|senha|token|cpf|card|cart[aã]o|security/i;
export function whatsappUrl(title: string, fields: Record<string, unknown>, protocol?: string | number, labels: Record<string,string> = {}) {
  const lines = Object.entries(fields).filter(([k,v]) => v !== undefined && v !== "" && !SENSITIVE.test(k)).map(([k,v]) => `${labels[k] || k}: ${String(v)}`);
  const message = [
    `Olá, equipe Opportunity! Acabei de preencher o formulário de ${title} no site e gostaria de confirmar o atendimento.`,
    "", ...lines, "",
    `Origem: formulário do site (${location.pathname})`,
    `Data/hora do envio: ${new Date().toLocaleString("pt-BR")}`,
    protocol ? `Protocolo: ${protocol}` : "",
    "", "Próximo passo: por favor, confirmem o recebimento e me orientem sobre a próxima etapa. Obrigado(a)!",
  ].filter(Boolean).join("\n");
  return `https://wa.me/${TEAM_WHATSAPP}?text=${encodeURIComponent(message)}`;
}
export const WHATSAPP_NOTE = "Ao tocar em confirmar, o WhatsApp abrirá com a mensagem pronta. O envio só acontece quando você confirmar no aplicativo.";
