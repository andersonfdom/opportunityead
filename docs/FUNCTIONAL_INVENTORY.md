# Inventário funcional

| Funcionalidade | React previsto | Python previsto | Evidência |
|---|---|---|---|
| Cabeçalho, logo e menu de dez itens | Header, Navigation, MobileMenu | GET /api/site | Tema + theme_mods + nav_menu_item |
| Rodapé, WhatsApp contextual e canais | Footer, ContactLink | GET /api/site | Tema + opportunity_core_settings |
| Catálogo: busca, filtros, paginação, ordenação | CatalogPage, CourseCard | GET /api/courses; GET /api/categories | WooCommerce + inc/woocommerce.php |
| Categorias, tags e atributos de cursos | CategoryPage, CourseAttributes | GET /api/categories; GET /api/courses?category=&taxonomy= | wp_terms + taxonomias + postmeta |
| Preço vazio proíbe compra; produtos virtuais | CoursePage, CartPage | CartService / PricingService | Opportunity_Core_Commerce |
| Importador CSV/XLSX, matrizes, normalização e idempotência | CourseImportPage | POST /api/admin/imports/courses | Opportunity_Core_Course_Importer; limite 10 MB |
| Administração de páginas, status e menus | ContentAdmin, MenuAdmin | /api/admin/pages; /api/admin/menus | WordPress Core |
| Administração do catálogo, categorias, preço, mídia e metadados | CourseAdmin | /api/admin/courses; /api/admin/categories; /api/admin/media | WooCommerce + Core |
| Depoimentos: publicação, ordem, capa e vídeo validado | TestimonialAdmin, TestimonialsCarousel, VideoModal | GET /api/testimonials; /api/admin/testimonials | op_testimonial; atualmente sem registros |
| Másteres por UF com autorização de divulgação | MasterStatesPage, MasterAdmin | GET /api/masters; /api/admin/masters | op_master_state; atualmente sem registros |
| Settings públicos/privados e planos vinculados a produtos | SettingsAdmin, Plans | GET /api/site; PUT /api/admin/settings | Opportunity_Core_Settings |
| Leads privados, status e notificação | LeadAdmin | GET /api/admin/leads; LeadNotificationService | opportunity_lead; um registro privado |
| Carrinho e sessão de visitante | CartPage | GET /api/cart; PUT /api/cart/items | WooCommerce; preservar regra de venda individual |
| Cupons e cálculo do total no servidor | CouponForm | POST /api/cart/coupons; DELETE /api/cart/coupons/{code}; PricingService | WooCommerce; nenhum cupom cadastrado |
| Checkout cartão de crédito Mercado Pago | CheckoutPage | POST /api/orders; POST /api/orders/{id}/payment | gateway custom habilitado; tokenização no navegador |
| Checkout Pix Mercado Pago | PixPayment | POST /api/orders/{id}/payment; GET /api/orders/{id} | gateway pix habilitado |
| Notificações de pagamento verificadas e idempotentes | OrderStatusPage | POST /api/webhooks/mercadopago | plugin Mercado Pago; validação de assinatura/API |
| Pedidos, status, cancelamento e reembolso | OrderAdmin, AccountOrders | /api/admin/orders; PaymentService | WooCommerce; zero pedidos históricos |
| Login, logout, recuperação e perfil/endereço | AccountPage | /api/auth/*; /api/account/* | WordPress/WooCommerce; cadastro público desabilitado |
| Sincronização de cursos, aulas, capa, preços e SKU Escola Avançada | IntegrationAdmin | POST /api/admin/integrations/escola/sync | Escola Avançada cursos/listar e cursos/aulas |
| Localização/criação de aluno e vínculo do curso após processing | EnrollmentStatus | EnrollmentService + outbox | Escola Avançada usuarios/listar, novo, vinculocurso |
| Notificação de acesso e bloqueio após cancelamento | IntegrationAdmin | EnrollmentService + outbox | Escola Avançada usuarios/envioemail, editar |
| Fluent Forms: cinco definições preservadas, sem submissões | NativeForm, FormDefinitionEditor, NativePluginAdmin | /api/native-forms; /api/admin/native-forms | Motor independente implementado/testado; cinco formulários mantidos inativos como na origem |
| FluentBooking: evento de 30 min, disponibilidade e agendamento | BookingPage, ScheduleEditor, NativePluginAdmin | /api/booking/*; /api/admin/booking/* | Motor independente, capacidade/remarcação/cancelamento/ICS/notificação testados; evento mantido inativo |
| Posts, comentários e moderação | ContentCard (index.php original), CommentsAdmin | /api/pages/resolve; /api/archives/{kind}/{slug}; /api/admin/comments | Um post e um comentário publicados |
| Akismet / antispam | CommentsAdmin e proteções dos formulários | /api/admin/comments/{id}/check-spam; Akismet adapter | Adaptador implementado/testado isoladamente; desabilitado como na origem; homologação opcional pendente |
| SEO, URLs antigas, sitemap, robots, canonical e dados estruturados | Seo, renderização React no servidor | /sitemap.xml; /robots.txt; LegacyRedirectService | Core + tema; sem plugin SEO configurado |
| Backup e restauração de dados/arquivos | Procedimento operacional | backup_target.py, restore_target.py, backup_media.py | 25 tabelas restauradas em MySQL isolado, valores/contagens iguais; 1.114 arquivos com hashes verificados |
| Caches, logs, jobs e eventos com retenção | AdminJobs, JobResolution | OutboxWorker; /api/admin/jobs/{id}/resolve e history | Fila/worker/conciliador auditado implementados; retenção preserva registros sem expurgo; supervisão de produção pendente |
| Formulário contact: name, email, phone, message | LeadForm type=contact | POST /api/leads/contact | Opportunity_Core_Leads; consentimento, nonce/CSRF, honeypot, 5/900s |
| Formulário course_interest: name, email, phone, course, message | LeadForm type=course_interest | POST /api/leads/course_interest | Opportunity_Core_Leads; consentimento, nonce/CSRF, honeypot, 5/900s |
| Formulário representative: name, phone, dream, age, city, state, marital_status, education_experience, email opcional | LeadForm type=representative | POST /api/leads/representative | Opportunity_Core_Leads; consentimento, nonce/CSRF, honeypot, 5/900s |
| Formulário franchisee: name, phone, age, city, state, is_entrepreneur, marital_status, education_experience | LeadForm type=franchisee | POST /api/leads/franchisee | Opportunity_Core_Leads; consentimento, nonce/CSRF, honeypot, 5/900s |
| Formulário master_franchisee: name, age, city, email, commercial_phone | LeadForm type=master_franchisee | POST /api/leads/master_franchisee | Opportunity_Core_Leads; consentimento, nonce/CSRF, honeypot, 5/900s |
| Formulário school: name, role, student_count, phone, email | LeadForm type=school | POST /api/leads/school | Opportunity_Core_Leads; consentimento, nonce/CSRF, honeypot, 5/900s |
| Formulário city_hall: name, role, phone, email | LeadForm type=city_hall | POST /api/leads/city_hall | Opportunity_Core_Leads; consentimento, nonce/CSRF, honeypot, 5/900s |
| Formulário company: name, role, business_sector, employee_count, phone, email | LeadForm type=company | POST /api/leads/company | Opportunity_Core_Leads; consentimento, nonce/CSRF, honeypot, 5/900s |
| Formulário plan_interest: name, email, phone, plan | LeadForm type=plan_interest | POST /api/leads/plan_interest | Opportunity_Core_Leads; consentimento, nonce/CSRF, honeypot, 5/900s |
