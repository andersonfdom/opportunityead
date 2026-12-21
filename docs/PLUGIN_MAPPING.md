# Mapeamento de plugins

Ativação lida do banco, não deduzida da presença dos arquivos.

| Plugin | Versão declarada | Estado | Responsabilidade e migração |
|---|---|---|---|
| akismet | 5.7 | Inativo | Antispam de comentários; preservar opção/contrato se ativado. |
| all-in-one-wp-migration-unlimited-main | 6.77 | Ativo | Backup/restore/export operacional; substituir por backup verificável de MySQL/mídia, sem dependência PHP. |
| click-to-chat-for-whatsapp | 4.40 | Inativo | Contato WhatsApp; versão React mantém canais e contexto do tema. |
| escolaavancada | 1.0 | Ativo | Sincronização de catálogo e matrícula/bloqueio/notificação de alunos via API v2. |
| fluent-booking | 2.2.0 | Inativo | Evento, calendário, disponibilidade e reservas; um evento e nenhum booking. |
| fluentform | 6.2.9 | Inativo | Cinco formulários e metadados; zero submissões; preservar definições. |
| opportunity-core | 1.2.1 | Ativo | Cursos/importador, leads, depoimentos, másteres por UF, settings e regras comerciais. |
| woocommerce | 10.9.4 | Ativo | Catálogo, categorias, tags, preços, estoque, cupom, carrinho, checkout, conta, pedidos, sessões e jobs. |
| woocommerce-mercadopago | 8.8.1 | Ativo | Cartão e Pix ativos; notificações/status; Pro desabilitado. |
| wp-cachepress | 1.2.0 | Ativo | Código ofuscado com contas privilegiadas, persistência e injeção; não é cache normal. Quarentena lógica. |
| widget-compat-helper | não identificado | Ativo | Entrada ativa sem plugin principal inventariado por header; investigar artefatos/persistência, sem presumir widget legítimo. |

MU plugins e drop-ins `db.php`, `object-cache.php`: auditar separadamente; não executar loaders de payload nem copiar caches para o runtime. Temas alternativos não determinam o visual ativo.

## Implementação independente verificada

- Fluent Forms: contratos dos cinco formulários, componentes React, validação, editor e envios em FastAPI. Estado inativo preservado.
- FluentBooking: agenda semanal/exceções, fuso/antecedência/capacidade, reserva, cancelamento/remarcação, ICS e SMTP. Concorrência verificada em MySQL isolado; estado inativo preservado.
- Akismet: adaptador opcional e consulta administrativa implementados; erro do provedor nunca equivale a comentário aprovado. Inativo e sem chave/consulta externa nesta migração.
- All-in-One: backup/restore nativos MySQL e mídia, ensaio real de 25 tabelas/valores e 1.114 arquivos com hashes.
- Mercado Pago: chamadas sandbox de cartão/reembolso e Pix/cancelamento aprovadas. Webhook e checkout completo ainda precisam homologação HTTPS.
