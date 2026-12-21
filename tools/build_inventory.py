"""Build reviewable inventories from actual read-only audit evidence."""

from pathlib import Path
from collections import Counter
import json
import re
from audit_source import ROOT, WP, OUT, PRIVATE
from php_data import unserialize


def load(name):
    return [
        json.loads(line)
        for line in (PRIVATE / "source-database" / f"{name}.jsonl")
        .read_text(encoding="utf-8")
        .splitlines()
    ]


def md(name, text):
    (ROOT / "docs" / name).write_text(text, encoding="utf-8")


def main():
    posts = load("wp_posts")
    by_id = {p["ID"]: p for p in posts}
    meta = {}
    for item in load("wp_postmeta"):
        meta.setdefault(item["post_id"], {})[item["meta_key"]] = item["meta_value"]
    opts = {r["option_name"]: r["option_value"] for r in load("wp_options")}
    active = set(unserialize(opts["active_plugins"]).values())

    def route(p):
        if p["ID"] == int(opts["page_on_front"]):
            return "/"
        if p["post_type"] == "product":
            return "/produto/" + p["post_name"] + "/"
        if p["post_parent"] in by_id:
            return route(by_id[p["post_parent"]]) + p["post_name"] + "/"
        return "/" + p["post_name"] + "/"

    def page_component(p):
        return {
            "inicio": "HomePage",
            "institucional": "InstitutionalPage",
            "nossa-historia": "InstitutionalTopicPage",
            "missao": "InstitutionalTopicPage",
            "visao": "InstitutionalTopicPage",
            "valores": "InstitutionalTopicPage",
            "seja-um-representante": "RepresentativePage",
            "seja-um-franqueado": "FranchiseePage",
            "masteres-franqueados": "MasterStatesPage",
            "produtos": "ProductsPage",
            "diferenciais": "DifferencesPage",
            "cursos": "CatalogPage",
            "carrinho": "CartPage",
            "finalizar-compra": "CheckoutPage",
            "minha-conta": "AccountPage",
        }.get(
            p["post_name"],
            "CoursePage" if p["post_type"] == "product" else "ContentPage",
        )

    page_rows = []
    trace = []
    for p in posts:
        if p["post_type"] not in {"page", "product", "post"}:
            continue
        if p["post_type"] == "post" and p["post_status"] != "publish":
            continue
        legacy = (
            "/?page_id=" + str(p["ID"])
            if p["post_type"] == "page"
            else "/?p=" + str(p["ID"])
        )
        status = (
            "Pendente"
            if p["post_status"] == "publish"
            else "Preservar rascunho; não publicar"
        )
        endpoint = (
            "GET /api/courses/{slug}"
            if p["post_type"] == "product"
            else "GET /api/pages/{path}"
        )
        layout = page_component(p)
        function = {
            "HomePage": "hero, parcerias, catálogo, planos, vídeos e atendimento",
            "MasterStatesPage": "mapa e seletor acessível; dados publicados/autorizados por UF",
            "ProductsPage": "categorias, planos, formulários B2B e checkout condicionado a configuração",
            "RepresentativePage": "texto original, formulário representante e agendamento",
            "FranchiseePage": "texto original, formulário franqueado e agendamento",
            "CartPage": "itens, quantidades, totais, cupom, remoção e sessão",
            "CheckoutPage": "identificação, endereço, consentimentos, cartão/Pix e pedido",
            "AccountPage": "login, recuperação, pedidos, dados e endereços",
            "CatalogPage": "busca, categoria, paginação, ordenação e cards",
            "CoursePage": "imagem, descrição, preço se existente, horas/atributos, interesse ou compra",
        }.get(layout, "conteúdo, headings e navegação do template original")
        page_rows.append(
            f"| {p['ID']} | {p['post_title']} | `{legacy}` → `{route(p)}` | {layout}; header/footer originais | {function} | wp_posts + wp_postmeta + taxonomias/tema | {endpoint} | {status} |"
        )
        trace.append(
            f"| Página/produto #{p['ID']} — {p['post_title']} (`{legacy}`) | {layout} — `{route(p)}` | {endpoint} | {status} |"
        )
    md(
        "PAGE_INVENTORY.md",
        "# Inventário de páginas e produtos\n\nURLs por ID derivam de permalink_structure vazio. Caminhos legíveis são aliases a preservar; não representam uma captura HTTP do site. Páginas legais em rascunho não foram publicadas. Produtos são listados individualmente.\n\n| ID | Nome | URL original / caminho | Layout e componentes | Funcionalidades | Origem | Endpoint proposto | Status |\n|---|---|---|---|---|---|---|---|\n"
        + "\n".join(page_rows)
        + "\n",
    )
    features = [
        (
            "Cabeçalho, logo e menu de dez itens",
            "Header, Navigation, MobileMenu",
            "GET /api/site",
            "Tema + theme_mods + nav_menu_item",
        ),
        (
            "Rodapé, WhatsApp contextual e canais",
            "Footer, ContactLink",
            "GET /api/site",
            "Tema + opportunity_core_settings",
        ),
        (
            "Catálogo: busca, filtros, paginação, ordenação",
            "CatalogPage, CourseCard",
            "GET /api/courses; GET /api/categories",
            "WooCommerce + inc/woocommerce.php",
        ),
        (
            "Categorias, tags e atributos de cursos",
            "CategoryPage, CourseAttributes",
            "GET /api/categories/{slug}; GET /api/tags/{slug}",
            "wp_terms + taxonomias + postmeta",
        ),
        (
            "Preço vazio proíbe compra; produtos virtuais",
            "CoursePage, CartPage",
            "CartService / PricingService",
            "Opportunity_Core_Commerce",
        ),
        (
            "Importador CSV/XLSX, matrizes, normalização e idempotência",
            "CourseImportPage",
            "POST /api/admin/imports/courses",
            "Opportunity_Core_Course_Importer; limite 10 MB",
        ),
        (
            "Administração de páginas, status e menus",
            "ContentAdmin, MenuAdmin",
            "/api/admin/pages; /api/admin/menus",
            "WordPress Core",
        ),
        (
            "Administração do catálogo, categorias, preço, mídia e metadados",
            "CourseAdmin",
            "/api/admin/courses; /api/admin/categories; /api/admin/media",
            "WooCommerce + Core",
        ),
        (
            "Depoimentos: publicação, ordem, capa e vídeo validado",
            "TestimonialAdmin, TestimonialsCarousel, VideoModal",
            "GET /api/testimonials; /api/admin/testimonials",
            "op_testimonial; atualmente sem registros",
        ),
        (
            "Másteres por UF com autorização de divulgação",
            "MasterStatesPage, MasterAdmin",
            "GET /api/masters; /api/admin/masters",
            "op_master_state; atualmente sem registros",
        ),
        (
            "Settings públicos/privados e planos vinculados a produtos",
            "SettingsAdmin, Plans",
            "GET /api/site; PATCH /api/admin/settings",
            "Opportunity_Core_Settings",
        ),
        (
            "Leads privados, status e notificação",
            "LeadAdmin",
            "GET /api/admin/leads; LeadNotificationService",
            "opportunity_lead; um registro privado",
        ),
        (
            "Carrinho e sessão de visitante",
            "CartPage",
            "GET/POST/PATCH/DELETE /api/cart/items",
            "WooCommerce; preservar regra de venda individual",
        ),
        (
            "Cupons e cálculo do total no servidor",
            "CouponForm",
            "POST /api/cart/coupon; PricingService",
            "WooCommerce; nenhum cupom cadastrado",
        ),
        (
            "Checkout cartão de crédito Mercado Pago",
            "CheckoutPage",
            "POST /api/orders; POST /api/payments/card",
            "gateway custom habilitado; tokenização no navegador",
        ),
        (
            "Checkout Pix Mercado Pago",
            "PixPayment",
            "POST /api/payments/pix; GET /api/orders/{id}",
            "gateway pix habilitado",
        ),
        (
            "Notificações de pagamento verificadas e idempotentes",
            "OrderStatusPage",
            "POST /api/webhooks/mercadopago",
            "plugin Mercado Pago; validação de assinatura/API",
        ),
        (
            "Pedidos, status, cancelamento e reembolso",
            "OrderAdmin, AccountOrders",
            "/api/admin/orders; PaymentService",
            "WooCommerce; zero pedidos históricos",
        ),
        (
            "Login, logout, recuperação e perfil/endereço",
            "AccountPage",
            "/api/auth/*; /api/account/*",
            "WordPress/WooCommerce; cadastro público desabilitado",
        ),
        (
            "Sincronização de cursos, aulas, capa, preços e SKU Escola Avançada",
            "IntegrationAdmin",
            "POST /api/admin/integrations/escola/sync",
            "Escola Avançada cursos/listar e cursos/aulas",
        ),
        (
            "Localização/criação de aluno e vínculo do curso após processing",
            "EnrollmentStatus",
            "EnrollmentService + outbox",
            "Escola Avançada usuarios/listar, novo, vinculocurso",
        ),
        (
            "Notificação de acesso e bloqueio após cancelamento",
            "IntegrationAdmin",
            "EnrollmentService + outbox",
            "Escola Avançada usuarios/envioemail, editar",
        ),
        (
            "Fluent Forms: cinco definições preservadas, sem submissões",
            "LegacyFormsAdmin",
            "/api/admin/legacy-forms",
            "Plugin inativo; nenhum shortcode em conteúdo publicado",
        ),
        (
            "FluentBooking: evento de 30 min, disponibilidade e agendamento",
            "BookingPage, BookingAdmin",
            "/api/booking/*",
            "Plugin inativo; zero reservas; vínculo público não configurado",
        ),
        (
            "Posts, comentários e moderação",
            "PostPage, Comments, CommentsAdmin",
            "/api/posts; /api/comments; /api/admin/comments",
            "Um post e um comentário publicados",
        ),
        (
            "Akismet / antispam",
            "AdminSpamStatus",
            "SpamProtectionService",
            "Plugin inativo; contrato antispam a homologar se habilitado",
        ),
        (
            "SEO, URLs antigas, sitemap, robots, canonical e dados estruturados",
            "Seo, renderização React no servidor",
            "/sitemap.xml; /robots.txt; LegacyRedirectService",
            "Core + tema; sem plugin SEO configurado",
        ),
        (
            "Backup e restauração de dados/arquivos",
            "Procedimento operacional",
            "Comandos de backup/verificação, fora da API pública",
            "All-in-One WP Migration; seis arquivos históricos",
        ),
        (
            "Caches, logs, jobs e eventos com retenção",
            "AdminJobs",
            "OutboxWorker, logs sanitizados",
            "Action Scheduler / WooCommerce; dados históricos privados",
        ),
    ]
    forms = {
        "contact": "name, email, phone, message",
        "course_interest": "name, email, phone, course, message",
        "representative": "name, phone, dream, age, city, state, marital_status, education_experience, email opcional",
        "franchisee": "name, phone, age, city, state, is_entrepreneur, marital_status, education_experience",
        "master_franchisee": "name, age, city, email, commercial_phone",
        "school": "name, role, student_count, phone, email",
        "city_hall": "name, role, phone, email",
        "company": "name, role, business_sector, employee_count, phone, email",
        "plan_interest": "name, email, phone, plan",
    }
    for kind, fields in forms.items():
        features.append(
            (
                f"Formulário {kind}: {fields}",
                f"LeadForm type={kind}",
                f"POST /api/leads/{kind}",
                "Opportunity_Core_Leads; consentimento, nonce/CSRF, honeypot, 5/900s",
            )
        )
    for original, react, python, source in features:
        trace.append(f"| {original} | {react} | {python} | Pendente |")
    trace.append(
        "| Persistência/contas/injeção de wp-cachepress e loaders | Nenhum componente de negócio | Não executar nem migrar como comportamento | Evidência de comprometimento; preservada em cópia privada |"
    )
    md(
        "TRACEABILITY_MATRIX.md",
        "# Matriz de rastreabilidade\n\nStatus de implementação separado da identificação. Inclui configurações inativas para evitar descarte silencioso.\n\n| WordPress original | React | Python | Status |\n|---|---|---|---|\n"
        + "\n".join(trace)
        + "\n",
    )
    md(
        "FUNCTIONAL_INVENTORY.md",
        "# Inventário funcional\n\n| Funcionalidade | React previsto | Python previsto | Evidência |\n|---|---|---|---|\n"
        + "\n".join(f"| {a} | {b} | {c} | {d} |" for a, b, c, d in features)
        + "\n",
    )
    roles = {
        "akismet": "Antispam de comentários; preservar opção/contrato se ativado.",
        "all-in-one-wp-migration-unlimited-main": "Backup/restore/export operacional; substituir por backup verificável de MySQL/mídia, sem dependência PHP.",
        "click-to-chat-for-whatsapp": "Contato WhatsApp; versão React mantém canais e contexto do tema.",
        "escolaavancada": "Sincronização de catálogo e matrícula/bloqueio/notificação de alunos via API v2.",
        "fluent-booking": "Evento, calendário, disponibilidade e reservas; um evento e nenhum booking.",
        "fluentform": "Cinco formulários e metadados; zero submissões; preservar definições.",
        "opportunity-core": "Cursos/importador, leads, depoimentos, másteres por UF, settings e regras comerciais.",
        "woocommerce": "Catálogo, categorias, tags, preços, estoque, cupom, carrinho, checkout, conta, pedidos, sessões e jobs.",
        "woocommerce-mercadopago": "Cartão e Pix ativos; notificações/status; Pro desabilitado.",
        "wp-cachepress": "Código ofuscado com contas privilegiadas, persistência e injeção; não é cache normal. Quarentena lógica.",
        "widget-compat-helper": "Entrada ativa sem plugin principal inventariado por header; investigar artefatos/persistência, sem presumir widget legítimo.",
    }
    plugins = json.loads((OUT / "plugins.json").read_text(encoding="utf-8"))
    rows = []
    for slug, role in roles.items():
        info = next((x for x in plugins if x["directory"] == slug), {})
        state = "Ativo" if any(x.startswith(slug + "/") for x in active) else "Inativo"
        rows.append(
            f"| {slug} | {info.get('version','não identificado')} | {state} | {role} |"
        )
    md(
        "PLUGIN_MAPPING.md",
        "# Mapeamento de plugins\n\nAtivação lida do banco, não deduzida da presença dos arquivos.\n\n| Plugin | Versão declarada | Estado | Responsabilidade e migração |\n|---|---|---|---|\n"
        + "\n".join(rows)
        + "\n\nMU plugins e drop-ins `db.php`, `object-cache.php`: auditar separadamente; não executar loaders de payload nem copiar caches para o runtime. Temas alternativos não determinam o visual ativo.\n",
    )
    schema = json.loads((OUT / "source-schema.json").read_text(encoding="utf-8"))

    def target(name):
        if name in ["wp_posts", "wp_postmeta"]:
            return "opportunity_pages/courses/media/testimonials/masters/leads + legacy metadata"
        if name in [
            "wp_terms",
            "wp_termmeta",
            "wp_term_taxonomy",
            "wp_term_relationships",
        ]:
            return "opportunity_categories/tags/course_categories/menus"
        if name == "wp_options":
            return "opportunity_settings (allowlist); segredos apenas em ambiente"
        if name in ["wp_users", "wp_usermeta"]:
            return "opportunity_users/addresses após validar legitimidade; sessões não ativadas"
        if "fcal" in name:
            return "opportunity_calendars/events/bookings + arquivo privado"
        if "fluentform" in name or "ff_scheduled" in name:
            return "opportunity_form_definitions/submissions + arquivo privado"
        if "comment" in name:
            return "opportunity_comments"
        if "order" in name or "payment" in name:
            return "opportunity_orders/order_items/payments/payment_events"
        if "session" in name:
            return "não ativar sessões legadas; opportunity_carts novas"
        if "api_keys" in name or "webhook" in name:
            return "contrato de integração + ambiente; não expor tokens"
        if "product" in name or "category" in name:
            return "catálogo/atributos; índices derivados reconstruídos"
        if "action" in name or "log" in name:
            return "arquivo histórico privado; opportunity_outbox/audit_log novos"
        return "preservar backup; mapear configuração relevante, sem importar tabelas WP para runtime"

    table_rows = [
        f"| {r['TABLE_NAME']} | {r['records']} | {r['ENGINE']} | {target(r['TABLE_NAME'])} |"
        for r in schema
    ]
    md(
        "DATABASE_MAPPING.md",
        "# Mapeamento do banco\n\n68 tabelas de origem, 8.103 registros. Destino vazio na inspeção. Relações/colunas/chaves exatas em `audit/source-schema.json`. Tabelas WordPress usam principalmente relações lógicas por IDs; novas FKs serão explícitas. Nenhuma exclusão ou alteração feita.\n\n| Tabela original | Registros exatos no snapshot | Engine | Destino/estratégia |\n|---|---|---|---|\n"
        + "\n".join(table_rows)
        + "\n\nRelações centrais: posts.post_parent → posts.ID; postmeta.post_id → posts.ID; term_relationships.object_id → posts.ID; term_relationships.term_taxonomy_id → term_taxonomy; term_taxonomy.term_id → terms; usermeta.user_id → users.ID. Metadados ligam attachments, menus, SKU, horas e configurações de checkout. Hashes/sessões/secrets não são dados públicos.\n",
    )
    print(
        json.dumps(
            {
                "page_rows": len(page_rows),
                "features": len(features),
                "tables": len(schema),
                "traceability_rows": len(trace),
            }
        )
    )


if __name__ == "__main__":
    main()
