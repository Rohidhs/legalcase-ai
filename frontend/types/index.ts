export interface User {
  id: string;
  email: string;
  full_name: string | null;
  role: "user" | "admin";
  is_active: boolean;
  created_at: string;
}

export type CaseUrgency = "low" | "normal" | "high";
export type CaseStatus = "intake" | "classified" | "drafting" | "completed";

export interface CaseListItem {
  id: string;
  title: string;
  status: CaseStatus;
  urgency: CaseUrgency;
  category_id: number | null;
  subcategory_id: number | null;
  created_at: string;
  updated_at: string;
}

export interface CaseDetail extends CaseListItem {
  user_id: string;
  description: string;
  classification_confidence: number | null;
  classification_rationale: string | null;
  amount_involved: number | null;
  city: string | null;
  state: string | null;
  incident_date: string | null;
}

export interface CaseCreatePayload {
  title: string;
  description: string;
  category_id?: number | null;
  subcategory_id?: number | null;
  amount_involved?: number | null;
  city?: string | null;
  state?: string | null;
  incident_date?: string | null;
  urgency?: CaseUrgency;
}

export interface Category {
  id: number;
  name: string;
  description: string | null;
  subcategories: { id: number; name: string; description: string | null }[];
}

export interface DocumentAnalysis {
  document_category: string | null;
  ai_summary: string | null;
  confidence: number | null;
}

export interface CaseDocument {
  id: string;
  file_name: string;
  file_type: string;
  file_size_bytes: number | null;
  uploaded_at: string;
  analysis: DocumentAnalysis | null;
}

export interface ChecklistItem {
  key: string;
  label: string;
}

export interface EvidenceChecklist {
  missing: ChecklistItem[];
  covered: ChecklistItem[];
}

export type DraftType = "complaint_letter" | "email" | "legal_notice" | "evidence_summary" | "chronology";

export interface AdminUser {
  id: string;
  email: string;
  full_name: string | null;
  role: "user" | "admin";
  is_active: boolean;
  created_at: string;
}

export interface AdminCase {
  id: string;
  title: string;
  status: CaseStatus;
  urgency: CaseUrgency;
  category_name: string | null;
  subcategory_name: string | null;
  owner_email: string;
  created_at: string;
  updated_at: string;
}

export interface Analytics {
  total_users: number;
  total_cases: number;
  cases_by_status: Record<string, number>;
  cases_by_category: Record<string, number>;
  cases_last_30_days: number;
  most_common_category: string | null;
}

export interface ComplaintDraft {
  id: string;
  draft_type: DraftType | "procedure_guidance";
  content: string;
  version: number;
  is_user_edited: boolean;
  created_at: string;
  updated_at: string;
}

export interface CaseTaskItem {
  id: string;
  title: string;
  description: string | null;
  is_done: boolean;
  due_date: string | null;
  source: "ai_generated" | "manual";
  created_at: string;
}

export interface TimelineEvent {
  id: string;
  event_date: string;
  event_type: string;
  description: string;
  created_by: "ai" | "user";
  created_at: string;
}

export interface CaseFact {
  id: string;
  fact_key: string;
  fact_value: string | null;
  source: "ai_extracted" | "user_provided";
  created_at: string;
}

export interface ConversationTurn {
  role: "user" | "assistant";
  content: string;
}

export interface IntakeMessageResponse {
  reply: string;
  extracted_facts: Record<string, string>;
  is_complete: boolean;
}
