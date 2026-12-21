# Matriz de rastreabilidade

Atualização 12/11/2026: estados abaixo distinguem implementação de aceite. Evidências em `audit/tests.xml`, `audit/site-validation.json`, `audit/migration-validation.json` e `audit/endpoints.json`. Nenhuma linha implica homologação externa ou fidelidade integral aprovada.

Status de implementação separado da identificação. Inclui configurações inativas para evitar descarte silencioso.

| WordPress original | React | Python | Status |
|---|---|---|---|
| Página/produto #1 — Olá, mundo! (`/?p=1`) | ContentPage — `/ola-mundo/` | GET /api/pages/resolve?path= | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #2 — Página de exemplo (`/?page_id=2`) | ContentPage — `/pagina-exemplo/` | GET /api/pages/resolve?path= | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #3 — Política de privacidade (`/?page_id=3`) | ContentPage — `/politica-de-privacidade/` | GET /api/pages/resolve?path= | Preservar rascunho; não publicar |
| Página/produto #6 — Institucional (`/?page_id=6`) | InstitutionalPage — `/institucional/` | GET /api/pages/resolve?path= | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #7 — Seja um(a) Representante Opportunity (`/?page_id=7`) | RepresentativePage — `/seja-um-representante/` | GET /api/pages/resolve?path= | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #8 — Seja um(a) Franqueado(a) Opportunity (`/?page_id=8`) | FranchiseePage — `/seja-um-franqueado/` | GET /api/pages/resolve?path= | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #9 — Másteres Franqueados(as) Brasil (`/?page_id=9`) | MasterStatesPage — `/masteres-franqueados/` | GET /api/pages/resolve?path= | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #10 — Nossos Produtos (`/?page_id=10`) | ProductsPage — `/produtos/` | GET /api/pages/resolve?path= | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #11 — Nossos Diferenciais (`/?page_id=11`) | DifferencesPage — `/diferenciais/` | GET /api/pages/resolve?path= | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #22 — Início (`/?page_id=22`) | HomePage — `/` | GET /api/pages/resolve?path= | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #23 — Nossa História (`/?page_id=23`) | InstitutionalTopicPage — `/institucional/nossa-historia/` | GET /api/pages/resolve?path= | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #24 — Missão (`/?page_id=24`) | InstitutionalTopicPage — `/institucional/missao/` | GET /api/pages/resolve?path= | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #25 — Visão (`/?page_id=25`) | InstitutionalTopicPage — `/institucional/visao/` | GET /api/pages/resolve?path= | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #26 — Valores (`/?page_id=26`) | InstitutionalTopicPage — `/institucional/valores/` | GET /api/pages/resolve?path= | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #28 — Cursos (`/?page_id=28`) | CatalogPage — `/cursos/` | GET /api/pages/resolve?path= | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #29 — Carrinho (`/?page_id=29`) | CartPage — `/carrinho/` | GET /api/pages/resolve?path= | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #30 — Finalização da compra (`/?page_id=30`) | CheckoutPage — `/finalizar-compra/` | GET /api/pages/resolve?path= | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #31 — Minha conta (`/?page_id=31`) | AccountPage — `/minha-conta/` | GET /api/pages/resolve?path= | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #32 — Refund and Returns Policy (`/?page_id=32`) | ContentPage — `/refund_returns/` | GET /api/pages/resolve?path= | Preservar rascunho; não publicar |
| Página/produto #38 — ACSSES (`/?p=38`) | CoursePage — `/produto/acsses/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #39 — INGLÊS (`/?p=39`) | CoursePage — `/produto/ingles/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #40 — ARTES (`/?p=40`) | CoursePage — `/produto/artes/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #41 — ANÁLISE DE PERFIL COMPORTAMENTAL (`/?p=41`) | CoursePage — `/produto/analise-de-perfil-comportamental/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #42 — ENSINO FUNDAMENTAL E MÉDIO (`/?p=42`) | CoursePage — `/produto/ensino-fundamental-e-medio/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #43 — ALMOXARIFADO (`/?p=43`) | CoursePage — `/produto/almoxarifado/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #44 — AFTER EFFECTS (`/?p=44`) | CoursePage — `/produto/after-effects/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #45 — ESPANHOL (`/?p=45`) | CoursePage — `/produto/espanhol/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #46 — BIOLOGIA (`/?p=46`) | CoursePage — `/produto/biologia/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #47 — DEPARTAMENTO PESSOAL (`/?p=47`) | CoursePage — `/produto/departamento-pessoal/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #48 — AUTO CAD 2D e 3D (`/?p=48`) | CoursePage — `/produto/auto-cad-2d-e-3d/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #49 — LIBRAS (`/?p=49`) | CoursePage — `/produto/libras/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #50 — EDUCAÇÃO FÍSICA (`/?p=50`) | CoursePage — `/produto/educacao-fisica/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #51 — LOGÍSTICA 4.0 (`/?p=51`) | CoursePage — `/produto/logistica-4-0/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #52 — AUTOMAÇÃO COM ALEXA (`/?p=52`) | CoursePage — `/produto/automacao-com-alexa/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #53 — GEOGRAFIA (`/?p=53`) | CoursePage — `/produto/geografia/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #54 — ENERGIA SOLAR (`/?p=54`) | CoursePage — `/produto/energia-solar/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #55 — BLENDER 3D (`/?p=55`) | CoursePage — `/produto/blender-3d/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #56 — HISTÓRIA (`/?p=56`) | CoursePage — `/produto/historia/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #57 — NR-10 (`/?p=57`) | CoursePage — `/produto/nr-10/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #58 — CANVA (`/?p=58`) | CoursePage — `/produto/canva/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #59 — MATEMÁTICA (`/?p=59`) | CoursePage — `/produto/matematica/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #60 — NR-33 (`/?p=60`) | CoursePage — `/produto/nr-33/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #61 — CELULAR PARA IDOSOS (`/?p=61`) | CoursePage — `/produto/celular-para-idosos/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #62 — MATEMÁTICA PARA O ENEM (`/?p=62`) | CoursePage — `/produto/matematica-para-o-enem/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #63 — NR-34 (`/?p=63`) | CoursePage — `/produto/nr-34/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #64 — COREL DRAWL X8 (`/?p=64`) | CoursePage — `/produto/corel-drawl-x8/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #65 — PORTUGUÊS (`/?p=65`) | CoursePage — `/produto/portugues/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #66 — NR-35 (`/?p=66`) | CoursePage — `/produto/nr-35/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #67 — CRIAÇÃO DE APP ANDROID E IOS (`/?p=67`) | CoursePage — `/produto/criacao-de-app-android-e-ios/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #68 — QUÍMICA (`/?p=68`) | CoursePage — `/produto/quimica/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #69 — OPERADOR DE EMPILHADEIRA (`/?p=69`) | CoursePage — `/produto/operador-de-empilhadeira/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #70 — CRIAÇÃO DE GAME PROFISSIONAL (`/?p=70`) | CoursePage — `/produto/criacao-de-game-profissional/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #71 — SOCIOLOGIA (`/?p=71`) | CoursePage — `/produto/sociologia/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #72 — PÁ CARREGADEIRA (`/?p=72`) | CoursePage — `/produto/pa-carregadeira/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #73 — DROPSHIPPING (`/?p=73`) | CoursePage — `/produto/dropshipping/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #74 — TÉCNICAS DE REDAÇÃO (`/?p=74`) | CoursePage — `/produto/tecnicas-de-redacao/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #75 — PONTE ROLANTE (`/?p=75`) | CoursePage — `/produto/ponte-rolante/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #76 — EDIÇÃO DE VÍDEO PREMIERE (`/?p=76`) | CoursePage — `/produto/edicao-de-video-premiere/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #77 — LITERATURA (`/?p=77`) | CoursePage — `/produto/literatura/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #78 — RETROESCAVADEIRA (`/?p=78`) | CoursePage — `/produto/retroescavadeira/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #79 — EXCEL BÁSICO E AVANÇADO (`/?p=79`) | CoursePage — `/produto/excel-basico-e-avancado/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #80 — FILOSOFIA (`/?p=80`) | CoursePage — `/produto/filosofia/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #81 — SOLDA MIG/MAG (`/?p=81`) | CoursePage — `/produto/solda-mig-mag/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #82 — EXCEL KIDS (`/?p=82`) | CoursePage — `/produto/excel-kids/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #83 — FÍSICA (`/?p=83`) | CoursePage — `/produto/fisica/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #84 — SOLDA TIG (`/?p=84`) | CoursePage — `/produto/solda-tig/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #85 — HTML e CSS (`/?p=85`) | CoursePage — `/produto/html-e-css/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #86 — ELETRICISTA (`/?p=86`) | CoursePage — `/produto/eletricista/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #87 — ILLUSTRATOR 2022 (`/?p=87`) | CoursePage — `/produto/illustrator-2022/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #88 — TBO - TREINAMENTO BÁSICO OPERACIONAL (`/?p=88`) | CoursePage — `/produto/tbo-treinamento-basico-operacional/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #89 — INDESIGN (`/?p=89`) | CoursePage — `/produto/indesign/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #90 — INTELIGÊNCIA ARTIFICIAL (`/?p=90`) | CoursePage — `/produto/inteligencia-artificial/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #91 — INTRODUÇÃO A INFORMÁTICA (`/?p=91`) | CoursePage — `/produto/introducao-a-informatica/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #92 — JAVA SCRIPT (`/?p=92`) | CoursePage — `/produto/java-script/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #93 — LÓGICA DE PROGRAMAÇÃO (`/?p=93`) | CoursePage — `/produto/logica-de-programacao/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #94 — MANUTENÇÃO DE CELULAR (`/?p=94`) | CoursePage — `/produto/manutencao-de-celular/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #95 — MONTAGEM E MANUTENÇÃO DE PC (`/?p=95`) | CoursePage — `/produto/montagem-e-manutencao-de-pc/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #96 — OPERADOR DE PODCAST (`/?p=96`) | CoursePage — `/produto/operador-de-podcast/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #97 — PHOTSHOP CC (`/?p=97`) | CoursePage — `/produto/photshop-cc/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #98 — POWER BI (`/?p=98`) | CoursePage — `/produto/power-bi/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #99 — POWER POINT (`/?p=99`) | CoursePage — `/produto/power-point/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #100 — PHP (`/?p=100`) | CoursePage — `/produto/php/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #101 — ROBÓTICA (`/?p=101`) | CoursePage — `/produto/robotica/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #102 — SEGURANÇA NA INTERNET (`/?p=102`) | CoursePage — `/produto/seguranca-na-internet/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #103 — SKETCHUP (`/?p=103`) | CoursePage — `/produto/sketchup/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #104 — WORD (`/?p=104`) | CoursePage — `/produto/word/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #105 — WINDOWS 10 (`/?p=105`) | CoursePage — `/produto/windows-10/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #106 — WINDOWS 11 KIDS (`/?p=106`) | CoursePage — `/produto/windows-11-kids/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #107 — WINDOWS 11 (`/?p=107`) | CoursePage — `/produto/windows-11/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #108 — WORD KIDS (`/?p=108`) | CoursePage — `/produto/word-kids/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #109 — WORDPRESS (`/?p=109`) | CoursePage — `/produto/wordpress/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #110 — 3D STUDIO MAX BÁSICO (`/?p=110`) | CoursePage — `/produto/3d-studio-max-basico/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #111 — ADMINISTRAÇÃO DE EMPRESAS (`/?p=111`) | CoursePage — `/produto/administracao-de-empresas/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #112 — AGENTE DE PORTARIA (`/?p=112`) | CoursePage — `/produto/agente-de-portaria/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #113 — ATENDENTE DE FARMÁCIA (`/?p=113`) | CoursePage — `/produto/atendente-de-farmacia/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #114 — CONHECIMENTOS BANCÁRIOS (`/?p=114`) | CoursePage — `/produto/conhecimentos-bancarios/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #115 — CONTABILIDADE (`/?p=115`) | CoursePage — `/produto/contabilidade/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #116 — EMPREENDEDORISMO (`/?p=116`) | CoursePage — `/produto/empreendedorismo/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #117 — GESTÃO EM RH (`/?p=117`) | CoursePage — `/produto/gestao-em-rh/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #118 — HOTELARIA E TURISMO (`/?p=118`) | CoursePage — `/produto/hotelaria-e-turismo/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #119 — INVESTIMENTO MERCADO FINANCEIRO (`/?p=119`) | CoursePage — `/produto/investimento-mercado-financeiro/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #120 — MARKETING DIGITAL (`/?p=120`) | CoursePage — `/produto/marketing-digital/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #121 — MATEMÁTICA FINANCEIRA (`/?p=121`) | CoursePage — `/produto/matematica-financeira/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #122 — OPERADOR DE CAIXA (`/?p=122`) | CoursePage — `/produto/operador-de-caixa/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #123 — SUPERVISÃO PEDAGÓGICA (`/?p=123`) | CoursePage — `/produto/supervisao-pedagogica/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #124 — TÉCNICAS DE VENDAS (`/?p=124`) | CoursePage — `/produto/tecnicas-de-vendas/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #125 — TELEMARKETING (`/?p=125`) | CoursePage — `/produto/telemarketing/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #126 — ORATÓRIA (`/?p=126`) | CoursePage — `/produto/oratoria/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #127 — JORNALISMO (`/?p=127`) | CoursePage — `/produto/jornalismo/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #128 — CORRETOR DE IMÓVEIS (`/?p=128`) | CoursePage — `/produto/corretor-de-imoveis/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #129 — ESTOQUE E FATURAMENTO (`/?p=129`) | CoursePage — `/produto/estoque-e-faturamento/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #130 — ATUALIZAÇÃO EM RADIOLOGIA (`/?p=130`) | CoursePage — `/produto/atualizacao-em-radiologia/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #131 — AUXILIAR DE CRECHE (`/?p=131`) | CoursePage — `/produto/auxiliar-de-creche/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #132 — AUXILIAR DE NECRÓPSIA (`/?p=132`) | CoursePage — `/produto/auxiliar-de-necropsia/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #133 — AUXILIAR DE VETERINÁRIO (`/?p=133`) | CoursePage — `/produto/auxiliar-de-veterinario/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #134 — BARBEIRO (`/?p=134`) | CoursePage — `/produto/barbeiro/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #135 — CUIDADOR DE IDOSOS (`/?p=135`) | CoursePage — `/produto/cuidador-de-idosos/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #136 — DESIGNER DE CÍLIOS e SOBRANCELHA (`/?p=136`) | CoursePage — `/produto/designer-de-cilios-e-sobrancelha/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #137 — ANÁLISES CLÍNICAS (`/?p=137`) | CoursePage — `/produto/analises-clinicas/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #138 — AGENTE COMUNITÁRIO DE SAÚDE (`/?p=138`) | CoursePage — `/produto/agente-comunitario-de-saude/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #139 — TEOLOGIA HISTÓRICA (`/?p=139`) | CoursePage — `/produto/teologia-historica/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #140 — FISCAL DE LOJA (`/?p=140`) | CoursePage — `/produto/fiscal-de-loja/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #141 — FRENTISTA (`/?p=141`) | CoursePage — `/produto/frentista/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #142 — MANICURE E PEDICURE (`/?p=142`) | CoursePage — `/produto/manicure-e-pedicure/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #143 — MAQUIAGEM (`/?p=143`) | CoursePage — `/produto/maquiagem/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #144 — MASSAGEM MODELADORA (`/?p=144`) | CoursePage — `/produto/massagem-modeladora/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #145 — MEDIADOR ESCOLAR (`/?p=145`) | CoursePage — `/produto/mediador-escolar/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #146 — SOCORRISTA APH (`/?p=146`) | CoursePage — `/produto/socorrista-aph/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #148 — Administração (`/?p=148`) | CoursePage — `/produto/administracao/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #150 — Elaboração de Currículo (`/?p=150`) | CoursePage — `/produto/elaboracao-de-curriculo/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #152 — PhotoShop (`/?p=152`) | CoursePage — `/produto/photoshop/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #154 — Atendente de Farmácia (`/?p=154`) | CoursePage — `/produto/atendente-de-farmacia-2/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #156 — Illustrator (`/?p=156`) | CoursePage — `/produto/illustrator/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #158 — Criação de App Android (`/?p=158`) | CoursePage — `/produto/criacao-de-app-android/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #160 — Montagem e Manutenção de Computadores (`/?p=160`) | CoursePage — `/produto/montagem-e-manutencao-de-computadores/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #163 — Segurança na Internet (`/?p=163`) | CoursePage — `/produto/seguranca-na-internet-2/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #167 — Técnicas de Vendas (`/?p=167`) | CoursePage — `/produto/tecnicas-de-vendas-2/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #171 — Linux (`/?p=171`) | CoursePage — `/produto/linux/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #175 — Contabilidade (`/?p=175`) | CoursePage — `/produto/contabilidade-2/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #179 — Empreendedorismo (`/?p=179`) | CoursePage — `/produto/empreendedorismo-2/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #183 — Departamento Pessoal (`/?p=183`) | CoursePage — `/produto/departamento-pessoal-2/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #187 — Marketing Digital (`/?p=187`) | CoursePage — `/produto/marketing-digital-2/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #191 — Cuidador de Idosos (`/?p=191`) | CoursePage — `/produto/cuidador-de-idosos-2/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #195 — Recursos Humanos (`/?p=195`) | CoursePage — `/produto/recursos-humanos/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #199 — Edição de Vìdeo Premiere (`/?p=199`) | CoursePage — `/produto/edicao-de-video-premiere-2/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #203 — Instagram (`/?p=203`) | CoursePage — `/produto/instagram/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #208 — Massagem Modeladora (`/?p=208`) | CoursePage — `/produto/massagem-modeladora-3/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #211 — Excel Essencial e Avançado (`/?p=211`) | CoursePage — `/produto/excel-essencial-e-avancado/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #215 — Java (`/?p=215`) | CoursePage — `/produto/java/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #219 — Google Drive (`/?p=219`) | CoursePage — `/produto/google-drive/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #223 — Windows 10 (`/?p=223`) | CoursePage — `/produto/windows-10-2/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #227 — Word (`/?p=227`) | CoursePage — `/produto/word-2/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #231 — Power Point (`/?p=231`) | CoursePage — `/produto/power-point-2/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #235 — Corel Draw X8 (`/?p=235`) | CoursePage — `/produto/corel-draw-x8/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #239 — Operador de Telemarketing (`/?p=239`) | CoursePage — `/produto/operador-de-telemarketing/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #243 — Criação de Games (`/?p=243`) | CoursePage — `/produto/criacao-de-games/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #247 — Youtuber (`/?p=247`) | CoursePage — `/produto/youtuber/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #251 — Access (`/?p=251`) | CoursePage — `/produto/access/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #255 — Mídias Sociais (`/?p=255`) | CoursePage — `/produto/midias-sociais/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #259 — Blender 3D (`/?p=259`) | CoursePage — `/produto/blender-3d-2/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #263 — Wordpress (`/?p=263`) | CoursePage — `/produto/wordpress-2/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #267 — Bitcoin (`/?p=267`) | CoursePage — `/produto/bitcoin/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #271 — InDesign (`/?p=271`) | CoursePage — `/produto/indesign-2/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #275 — Introdução a Informática (`/?p=275`) | CoursePage — `/produto/introducao-a-informatica-2/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #280 — 3D Studio Max (`/?p=280`) | CoursePage — `/produto/3d-studio-max-2/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #283 — After Effects (`/?p=283`) | CoursePage — `/produto/after-effects-2/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #287 — Lógica de Programação (`/?p=287`) | CoursePage — `/produto/logica-de-programacao-2/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #291 — Google Adwords (`/?p=291`) | CoursePage — `/produto/google-adwords/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #295 — Criação de Loja Virtual (`/?p=295`) | CoursePage — `/produto/criacao-de-loja-virtual/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #299 — SketchUp (`/?p=299`) | CoursePage — `/produto/sketchup-2/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #303 — AutoCad 2D e 3D (`/?p=303`) | CoursePage — `/produto/autocad-2d-e-3d/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #307 — Inglês (`/?p=307`) | CoursePage — `/produto/ingles-2/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #310 — Operador de Caixa (`/?p=310`) | CoursePage — `/produto/operador-de-caixa-2/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #313 — Técnicas de Redação (`/?p=313`) | CoursePage — `/produto/tecnicas-de-redacao-2/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #317 — Matemática (`/?p=317`) | CoursePage — `/produto/matematica-2/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #321 — Manutenção de Celular (`/?p=321`) | CoursePage — `/produto/manutencao-de-celular-2/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #325 — Agente de Portaria (`/?p=325`) | CoursePage — `/produto/agente-de-portaria-2/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #329 — Designer de Cílios &amp; Sobrancelhas (`/?p=329`) | CoursePage — `/produto/designer-de-cilios-sobrancelhas/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #333 — História (`/?p=333`) | CoursePage — `/produto/historia-2/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #337 — Geografia (`/?p=337`) | CoursePage — `/produto/geografia-2/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #341 — Auxiliar de necrópsia (`/?p=341`) | CoursePage — `/produto/auxiliar-de-necropsia-2/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #345 — Socorrista APH (`/?p=345`) | CoursePage — `/produto/socorrista-aph-2/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #349 — Biologia (`/?p=349`) | CoursePage — `/produto/biologia-2/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #353 — Física (`/?p=353`) | CoursePage — `/produto/fisica-2/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #357 — Português (`/?p=357`) | CoursePage — `/produto/portugues-2/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #361 — Química (`/?p=361`) | CoursePage — `/produto/quimica-2/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #365 — Libras (`/?p=365`) | CoursePage — `/produto/libras-2/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #369 — Almoxarifado (`/?p=369`) | CoursePage — `/produto/almoxarifado-2/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #373 — Maquiagem (`/?p=373`) | CoursePage — `/produto/maquiagem-2/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #377 — Logística (`/?p=377`) | CoursePage — `/produto/logistica/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #381 — Auxiliar de Radiologia (`/?p=381`) | CoursePage — `/produto/auxiliar-de-radiologia/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #385 — Supervisão Pedagógica (`/?p=385`) | CoursePage — `/produto/supervisao-pedagogica-2/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #389 — Frentista (`/?p=389`) | CoursePage — `/produto/frentista-2/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #394 — Operador de Empilhadeira (`/?p=394`) | CoursePage — `/produto/operador-de-empilhadeira-3/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #397 — Auxiliar de Veterinária (`/?p=397`) | CoursePage — `/produto/auxiliar-de-veterinaria/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #401 — Elétrica (`/?p=401`) | CoursePage — `/produto/eletrica/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #405 — NR-10 (`/?p=405`) | CoursePage — `/produto/nr-10-2/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #409 — Power Bi (`/?p=409`) | CoursePage — `/produto/power-bi-2/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #413 — Digitação (`/?p=413`) | CoursePage — `/produto/digitacao/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #417 — Fiscal de Loja (`/?p=417`) | CoursePage — `/produto/fiscal-de-loja-2/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #421 — Dropshipping (`/?p=421`) | CoursePage — `/produto/dropshipping-2/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #425 — Manicure e Pedicure (`/?p=425`) | CoursePage — `/produto/manicure-e-pedicure-2/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #429 — English (`/?p=429`) | CoursePage — `/produto/english/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #433 — Criação de App Android e iOS (`/?p=433`) | CoursePage — `/produto/criacao-de-app-android-e-ios-2/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #437 — Energia Solar (`/?p=437`) | CoursePage — `/produto/energia-solar-2/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #441 — Barbeiro Profissional (`/?p=441`) | CoursePage — `/produto/barbeiro-profissional/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #445 — Ponte Rolante (`/?p=445`) | CoursePage — `/produto/ponte-rolante-2/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #449 — Mediador Escolar (`/?p=449`) | CoursePage — `/produto/mediador-escolar-2/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #453 — Canva (`/?p=453`) | CoursePage — `/produto/canva-2/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #457 — Espanhol (`/?p=457`) | CoursePage — `/produto/espanhol-2/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #461 — Mentoria - Condição Especial Racco CL (`/?p=461`) | CoursePage — `/produto/mentoria-condicao-especial-racco-cl/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Página/produto #465 — Plano TOTAL (RACCO) (`/?p=465`) | CoursePage — `/produto/plano-total-racco/` | GET /api/courses/{slug} | Migrado; HTTP/SSR validado; comparação visual final pendente |
| Cabeçalho, logo e menu de dez itens | Header, Navigation, MobileMenu | GET /api/site | Implementado; validação local parcial; aceite visual/funcional pendente |
| Rodapé, WhatsApp contextual e canais | Footer, ContactLink | GET /api/site | Implementado; validação local parcial; aceite visual/funcional pendente |
| Catálogo: busca, filtros, paginação, ordenação | CatalogPage, CourseCard | GET /api/courses; GET /api/categories | Implementado; validação local parcial; aceite visual/funcional pendente |
| Categorias, tags e atributos de cursos | CategoryPage, CourseAttributes | GET /api/categories; GET /api/courses?category=&taxonomy= | Implementado; validação local parcial; aceite visual/funcional pendente |
| Preço vazio proíbe compra; produtos virtuais | CoursePage, CartPage | CartService / PricingService | Implementado; validação local parcial; aceite visual/funcional pendente |
| Importador CSV/XLSX, matrizes, normalização e idempotência | CourseImportPage | POST /api/admin/imports/courses | Implementado; validação local parcial; aceite visual/funcional pendente |
| Administração de páginas, status e menus | ContentAdmin, MenuAdmin | /api/admin/pages; /api/admin/menus | Implementado; validação local parcial; aceite visual/funcional pendente |
| Administração do catálogo, categorias, preço, mídia e metadados | CourseAdmin | /api/admin/courses; /api/admin/categories; /api/admin/media | Implementado; validação local parcial; aceite visual/funcional pendente |
| Depoimentos: publicação, ordem, capa e vídeo validado | TestimonialAdmin, TestimonialsCarousel, VideoModal | GET /api/testimonials; /api/admin/testimonials | Implementado; validação local parcial; aceite visual/funcional pendente |
| Másteres por UF com autorização de divulgação | MasterStatesPage, MasterAdmin | GET /api/masters; /api/admin/masters | Implementado; validação local parcial; aceite visual/funcional pendente |
| Settings públicos/privados e planos vinculados a produtos | SettingsAdmin, Plans | GET /api/site; PUT /api/admin/settings | Implementado; validação local parcial; aceite visual/funcional pendente |
| Leads privados, status e notificação | LeadAdmin | GET /api/admin/leads; LeadNotificationService | Lead migrado e gestão implementada; SMTP local com TLS aprovado; entrega externa pendente |
| Carrinho e sessão de visitante | CartPage | GET /api/cart; PUT /api/cart/items | Implementado; validação local parcial; aceite visual/funcional pendente |
| Cupons e cálculo do total no servidor | CouponForm | POST /api/cart/coupons; DELETE /api/cart/coupons/{code}; PricingService | Implementado; validação local parcial; aceite visual/funcional pendente |
| Checkout cartão de crédito Mercado Pago | CheckoutPage | POST /api/orders; POST /api/orders/{id}/payment | Implementado/testado; chamadas reais de cartão/reembolso e Pix/cancelamento aprovadas no sandbox; checkout integrado/webhook pendentes |
| Checkout Pix Mercado Pago | PixPayment | POST /api/orders/{id}/payment; GET /api/orders/{id} | Implementado/testado; chamadas reais de cartão/reembolso e Pix/cancelamento aprovadas no sandbox; checkout integrado/webhook pendentes |
| Notificações de pagamento verificadas e idempotentes | OrderStatusPage | POST /api/webhooks/mercadopago | Implementado e testado isoladamente; homologação sandbox pendente |
| Pedidos, status, cancelamento e reembolso | OrderAdmin, AccountOrders | /api/admin/orders; PaymentService | Implementado/testado; chamadas reais de cartão/reembolso e Pix/cancelamento aprovadas no sandbox; checkout integrado/webhook pendentes |
| Login, logout, recuperação e perfil/endereço | AccountPage | /api/auth/*; /api/account/* | Implementado/testado; administrador ativo; recuperação SMTP pendente |
| Sincronização de cursos, aulas, capa, preços e SKU Escola Avançada | IntegrationAdmin | POST /api/admin/integrations/escola/sync | Implementado e testado isoladamente; homologação sandbox pendente |
| Localização/criação de aluno e vínculo do curso após processing | EnrollmentStatus | EnrollmentService + outbox | Implementado e testado isoladamente; homologação sandbox pendente |
| Notificação de acesso e bloqueio após cancelamento | IntegrationAdmin | EnrollmentService + outbox | Implementado e testado isoladamente; homologação sandbox pendente |
| Fluent Forms: cinco definições preservadas, sem submissões | NativeForm, FormDefinitionEditor, NativePluginAdmin | /api/native-forms; /api/admin/native-forms | Motor independente implementado/testado; cinco formulários mantidos inativos como na origem |
| FluentBooking: evento de 30 min, disponibilidade e agendamento | BookingPage, ScheduleEditor, NativePluginAdmin | /api/booking/*; /api/admin/booking/* | Motor independente, capacidade/remarcação/cancelamento/ICS/notificação testados; evento mantido inativo |
| Posts, comentários e moderação | ContentCard (index.php original), CommentsAdmin | /api/pages/resolve; /api/archives/{kind}/{slug}; /api/admin/comments | Implementado; validação local parcial; aceite visual/funcional pendente |
| Akismet / antispam | CommentsAdmin e proteções dos formulários | /api/admin/comments/{id}/check-spam; Akismet adapter | Adaptador implementado/testado isoladamente; desabilitado como na origem; homologação opcional pendente |
| SEO, URLs antigas, sitemap, robots, canonical e dados estruturados | Seo, renderização React no servidor | /sitemap.xml; /robots.txt; LegacyRedirectService | Implementado; validação local parcial; aceite visual/funcional pendente |
| Backup e restauração de dados/arquivos | Procedimento operacional | backup_target.py, restore_target.py, backup_media.py | 25 tabelas restauradas em MySQL isolado, valores/contagens iguais; 1.114 arquivos com hashes verificados |
| Caches, logs, jobs e eventos com retenção | AdminJobs, JobResolution | OutboxWorker; /api/admin/jobs/{id}/resolve e history | Fila/worker/conciliador auditado implementados; retenção preserva registros sem expurgo; supervisão de produção pendente |
| Formulário contact: name, email, phone, message | LeadForm type=contact | POST /api/leads/contact | API/React implementados; contratos testados; SMTP local aprovado; entrega externa e aceite visual pendentes |
| Formulário course_interest: name, email, phone, course, message | LeadForm type=course_interest | POST /api/leads/course_interest | API/React implementados; contratos testados; SMTP local aprovado; entrega externa e aceite visual pendentes |
| Formulário representative: name, phone, dream, age, city, state, marital_status, education_experience, email opcional | LeadForm type=representative | POST /api/leads/representative | API/React implementados; contratos testados; SMTP local aprovado; entrega externa e aceite visual pendentes |
| Formulário franchisee: name, phone, age, city, state, is_entrepreneur, marital_status, education_experience | LeadForm type=franchisee | POST /api/leads/franchisee | API/React implementados; contratos testados; SMTP local aprovado; entrega externa e aceite visual pendentes |
| Formulário master_franchisee: name, age, city, email, commercial_phone | LeadForm type=master_franchisee | POST /api/leads/master_franchisee | API/React implementados; contratos testados; SMTP local aprovado; entrega externa e aceite visual pendentes |
| Formulário school: name, role, student_count, phone, email | LeadForm type=school | POST /api/leads/school | API/React implementados; contratos testados; SMTP local aprovado; entrega externa e aceite visual pendentes |
| Formulário city_hall: name, role, phone, email | LeadForm type=city_hall | POST /api/leads/city_hall | API/React implementados; contratos testados; SMTP local aprovado; entrega externa e aceite visual pendentes |
| Formulário company: name, role, business_sector, employee_count, phone, email | LeadForm type=company | POST /api/leads/company | API/React implementados; contratos testados; SMTP local aprovado; entrega externa e aceite visual pendentes |
| Formulário plan_interest: name, email, phone, plan | LeadForm type=plan_interest | POST /api/leads/plan_interest | API/React implementados; contratos testados; SMTP local aprovado; entrega externa e aceite visual pendentes |
| Persistência/contas/injeção de wp-cachepress e loaders | Nenhum componente de negócio | Não executar nem migrar como comportamento | Evidência de comprometimento; preservada em cópia privada |
