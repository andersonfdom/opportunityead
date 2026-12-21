export interface MenuItem {
  id: number;
  parent: number;
  label: string;
  url: string;
}
export interface Site {
  name: string;
  description: string;
  menu: MenuItem[];
  header_layout: string;
  footer_layout: string;
  public_settings: Record<string, string>;
  logo: string;
  privacy_url: string;
  booking_url: string;
  login_url: string;
  source_site: string;
}
export interface Page {
  id: number;
  legacy_id: number;
  path: string;
  slug: string;
  title: string;
  template: string;
  content: string;
  layout: string;
  seo: Record<string, string>;
  kind: string;
}
export interface Category {
  id: number;
  slug: string;
  name: string;
  kind: string;
  count?: number;
}
export interface Course {
  id: number;
  legacy_id: number;
  slug: string;
  title: string;
  description: string;
  excerpt: string;
  price: string | null;
  regular_price: string | null;
  hours: number | null;
  image: string;
  image_alt: string;
  sku: string | null;
  purchasable: boolean;
  categories: Category[];
  attributes: Record<string, { name: string; value: string }>;
  path: string;
  seo: Record<string, string>;
}
export interface CourseList {
  items: Course[];
  total: number;
  page: number;
  limit: number;
}
export interface FormField {
  name?: string;
  label: string;
  type?: string;
  required?: boolean;
  max?: number;
  min?: number;
  min_value?: number;
  max_value?: number;
  options?: Record<string, string>;
  autocomplete?: string;
  placeholder?: string;
  full?: boolean;
}
export interface FormContract {
  label: string;
  fields: Record<string, FormField>;
  csrf: string;
}
export interface FormProps {
  type: string;
  title?: string;
  description?: string;
  fields?: FormField[];
  hidden_fields?: Record<string, string>;
  submit_label?: string;
  compact?: boolean;
}
export interface CartItem {
  course_id: number;
  slug: string;
  title: string;
  image: string;
  quantity: number;
  unit_price: string;
  subtotal: string;
}
export interface Cart {
  items: CartItem[];
  total: string;
  subtotal: string;
  currency: string;
  coupons: { code: string; amount: string; invalid?: boolean }[];
  coupon_errors: string[];
}
export interface Order {
  id: number;
  status: string;
  total: string;
  items: CartItem[];
  payment_id: string | null;
  payment: {
    status?: string;
    status_detail?: string;
    method?: string;
    qr_code?: string;
    qr_code_base64?: string;
    ticket_url?: string;
    expires_at?: string;
  };
  access_token: string;
}
export interface User {
  id: number;
  name: string;
  email: string;
  role: string;
}
export interface Bootstrap {
  bookingEvents?: import("./pages/BookingPage").AgendaEvent[];
  bookingManage?: boolean;
  site: Site;
  page?: Page;
  course?: Course;
  catalog?: CourseList;
  featured?: CourseList;
  categories?: Category[];
  path: string;
  search: string;
  notFound?: boolean;
  archiveTitle?: string;
  searchResults?: {
    items: import("./components/ContentCard").ContentItem[];
    total: number;
    page: number;
    limit: number;
  };
}
