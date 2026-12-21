<?php
// Offline migration adapter. Uses only reviewed templates, no WordPress bootstrap,
// database, HTTP, cron, plugin activation or filesystem mutation.
define('ABSPATH', __DIR__);
define('OBJECT', 'OBJECT');
define('OPPORTUNITY_EAD_URI', '/theme');
$theme = __DIR__ . '/../artifacts/private/reference';
$current_slug = '';
function __($s,$d=''){return $s;}
function esc_html($s){return htmlspecialchars((string)$s,ENT_QUOTES|ENT_SUBSTITUTE,'UTF-8');}
function esc_attr($s){return esc_html($s);}
function esc_url($s){return esc_attr($s);}
function esc_url_raw($s,$p=[]){return $s;}
function esc_html__($s,$d=''){return esc_html($s);}
function esc_attr__($s,$d=''){return esc_attr($s);}
function esc_html_e($s,$d=''){echo esc_html($s);}
function esc_attr_e($s,$d=''){echo esc_attr($s);}
function sanitize_text_field($s){return trim(strip_tags((string)$s));}
function sanitize_email($s){return $s;}
function sanitize_key($s){return strtolower(preg_replace('/[^a-zA-Z0-9_-]/','',(string)$s));}
function sanitize_url($s){return $s;}
function absint($v){return abs((int)$v);}
function home_url($s='/'){return '/'.ltrim($s,'/');}
function site_url($s='/'){return home_url($s);}
function wp_make_link_relative($s){return $s;}
function get_header(){}
function get_footer(){}
function get_option($key,$default=[]){
 if($key==='opportunity_core_settings')return ['whatsapp'=>'https://oe-contact.invalid','booking_url'=>'https://oe-booking.invalid','platform_login_url'=>'/minha-conta/'];
 return $default;
}
function is_page(){return true;}
function is_singular(){return true;}
function get_post_field($key,$id){global $current_slug;return $current_slug;}
function get_queried_object_id(){return 0;}
function get_the_title(){global $current_slug;return $current_slug;}
function get_privacy_policy_url(){return '/politica-de-privacidade/';}
function wp_strip_all_tags($s){return strip_tags($s);}
function post_type_exists($s){return false;}
function taxonomy_exists($s){return in_array($s,['product_cat','opportunity_course_category']);}
function get_posts($args){return [];}
class WP_Post{}
class WP_Term {public $slug;function __construct($slug){$this->slug=$slug;}}
function get_term_by($key,$value,$tax){return new WP_Term($value);}
function get_term_link($term){return '/categoria-curso/'.$term->slug.'/';}
function is_wp_error($v){return false;}
function get_page_by_path($path,$output=null,$type=null){return null;}
function get_permalink($id){return $id===28?'/cursos/':'/';}
function wc_get_page_id($kind){return $kind==='shop'?28:0;}
function get_post_type_archive_link($s){return '/cursos/';}
function current_user_can($c){return false;}
function wp_reset_postdata(){}
function number_format_i18n($n,$d=0){return number_format($n,$d,',','.');}
function add_query_arg($a,$b=null,$c=null){
 if(is_array($a)){$q=$a;$url=$b;}else{$q=[$a=>$b];$url=$c;}
 return $url.(str_contains($url,'?')?'&':'?').http_build_query($q);
}
function get_template_part($name,$variant=null,$args=[]){
 if($name==='template-parts/lead-form')echo '<oe-form data-props="'.esc_attr(json_encode($args,JSON_UNESCAPED_UNICODE|JSON_THROW_ON_ERROR)).'"></oe-form>';
 elseif($name==='template-parts/video-testimonials')echo '<oe-testimonials></oe-testimonials>';
 else throw new Exception('Unexpected template part');
}
function opportunity_ead_institutional_topics(){return ['nossa-historia'=>['title'=>'Nossa História'],'missao'=>['title'=>'Missão'],'visao'=>['title'=>'Visão'],'valores'=>['title'=>'Valores']];}
function language_attributes(){echo 'lang="pt-BR"';}
function bloginfo($key){echo $key==='charset'?'UTF-8':'Opportunity EAD';}
function body_class(){echo 'class="has-js"';}
function wp_head(){}
function wp_body_open(){}
function wp_footer(){}
function has_custom_logo(){return false;}
function wp_nav_menu($args){echo '<oe-navigation data-location="'.esc_attr($args['theme_location']).'"></oe-navigation>';}
function wp_date($format){return '2026';}
require $theme.'/inc/template-tags.php';
$templates=['inicio'=>'front-page.php','institucional'=>'page-institucional.php','seja-um-representante'=>'page-seja-um-representante.php','seja-um-franqueado'=>'page-seja-um-franqueado.php','masteres-franqueados'=>'page-masteres-franqueados.php','produtos'=>'page-produtos.php','diferenciais'=>'page-diferenciais.php','nossa-historia'=>'page-institucional-topico.php','missao'=>'page-institucional-topico.php','visao'=>'page-institucional-topico.php','valores'=>'page-institucional-topico.php','header'=>'header.php','footer'=>'footer.php'];
$out=[];
function render_template($filename){
 global $theme;
 ob_start();require $theme.'/'.$filename;return ob_get_clean();
}
foreach($templates as $templateKey=>$filename){
 $current_slug=$templateKey;
 $out[$templateKey]=render_template($filename);
}
echo json_encode($out,JSON_UNESCAPED_UNICODE|JSON_PRETTY_PRINT|JSON_THROW_ON_ERROR);
