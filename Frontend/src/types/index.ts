export type UserRole = 'customer' | 'agent' | 'admin';

export type TicketStatus = 'open' | 'in_progress' | 'waiting' | 'resolved' | 'closed';

export type TicketPriority = 'low' | 'normal' | 'high' | 'urgent';

export type ArticleStatus = 'draft' | 'published' | 'archived';

export interface User {
  id: number;
  name: string;
  email: string;
  role: UserRole;
  is_active: boolean;
  created_at: string;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export interface Ticket {
  id: number;
  subject: string;
  description: string;
  status: TicketStatus;
  priority: TicketPriority;
  customer_id: number;
  customer_name: string | null;
  customer_email: string | null;
  assignee_id: number | null;
  assignee_name: string | null;
  created_at: string;
  updated_at: string;
}

export interface TicketStatusHistory {
  id: number;
  ticket_id: number;
  changed_by: number;
  actor_name: string | null;
  old_status: string;
  new_status: string;
  created_at: string;
}

export interface TicketAssignmentHistory {
  id: number;
  ticket_id: number;
  changed_by: number;
  actor_name: string | null;
  old_assignee_id: number | null;
  old_assignee_name: string | null;
  new_assignee_id: number | null;
  new_assignee_name: string | null;
  created_at: string;
}

export interface TicketDetail extends Ticket {
  status_history: TicketStatusHistory[];
  assignment_history: TicketAssignmentHistory[];
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}

export interface TicketMessage {
  id: number;
  ticket_id: number;
  author_id: number;
  author_name: string | null;
  author_role: UserRole | null;
  body: string;
  is_internal: boolean;
  created_at: string;
}

export interface Attachment {
  id: number;
  ticket_id: number;
  uploader_id: number;
  uploader_name: string | null;
  original_name: string;
  content_type: string;
  size: number;
  created_at: string;
}

export interface ArticleCategory {
  id: number;
  name: string;
  slug: string;
}

export interface Article {
  id: number;
  title: string;
  slug: string;
  summary: string;
  content: string;
  status: ArticleStatus;
  category_id: number | null;
  category_name: string | null;
  category_slug: string | null;
  author_id: number;
  author_name: string | null;
  created_at: string;
  updated_at: string;
}

export interface FAQCategory {
  id: number;
  name: string;
  slug: string;
}

export interface FAQ {
  id: number;
  category_id: number;
  category_name: string | null;
  category_slug: string | null;
  question: string;
  answer: string;
  display_order: number;
  is_published: boolean;
  created_at: string;
}

export interface AuditLog {
  id: number;
  actor_id: number;
  action: string;
  target_type: string;
  target_id: number | null;
  details: string;
  created_at: string;
}

export interface DashboardSummary {
  role: UserRole;
  total_tickets: number;
  open_tickets: number;
  in_progress_tickets: number;
  waiting_tickets: number;
  resolved_tickets: number;
  closed_tickets: number;
  unassigned_tickets: number | null;
  assigned_to_me: number | null;
  urgent_tickets: number | null;
  total_users: number | null;
  active_users: number | null;
  total_agents: number | null;
  published_articles: number | null;
  draft_articles: number | null;
  published_faqs: number | null;
  recent_tickets: Ticket[];
  recent_audit_logs: AuditLog[];
}
