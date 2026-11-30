export interface User {
  id: number;
  email: string;
  full_name: string;
  role: 'farmer' | 'staff' | 'admin' | 'compliance_officer';
  society_id?: string;
  is_active: boolean;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export interface Society {
  id: number;
  society_id: string;
  name: string;
  society_type: string;
  district: string;
  taluk: string;
  registration_no: string;
  registered_on?: string;
  status: string;
  bye_law_version: string;
  members_count?: number;
}

export interface Member {
  id: number;
  member_id: string;
  society_id: string;
  name: string;
  village: string;
  phone_masked?: string;
  land_acres: number;
  primary_crop?: string;
  member_since?: string;
  membership_status: string;
  preferred_language: string;
}

export interface MembershipApplication {
  id: number;
  application_no: string;
  society_id: string;
  applicant_name: string;
  applicant_phone?: string;
  village: string;
  land_acres: number;
  primary_crop?: string;
  applied_date: string;
  status: 'PENDING' | 'APPROVED' | 'REJECTED' | 'NEEDS_DOCUMENTS';
  reviewer_notes?: string;
  reviewer_name?: string;
  reviewed_at?: string;
}

export interface ComplianceCheck {
  id: number;
  society_id: string;
  requirement_id: number;
  requirement_code: string;
  category: string;
  title: string;
  legal_reference: string;
  status: 'PASS' | 'NEEDS_REVIEW' | 'MISSING' | 'NOT_APPLICABLE' | 'PENDING';
  evidence_document?: string;
  remarks?: string;
  checked_by?: string;
  checked_at?: string;
}

export interface ComplianceIssue {
  id: number;
  issue_code: string;
  society_id: string;
  category: string;
  description: string;
  severity: 'LOW' | 'MEDIUM' | 'HIGH';
  assigned_to?: string;
  due_date?: string;
  status: 'OPEN' | 'IN_PROGRESS' | 'RESOLVED' | 'CLOSED';
  resolution_notes?: string;
}

export interface Meeting {
  id: number;
  meeting_id: string;
  society_id: string;
  meeting_type: string;
  scheduled_date: string;
  location: string;
  agenda?: string;
  notice_sent_date?: string;
  attendance_count: number;
  minutes_status: string;
  status: string;
  created_at: string;
  resolutions: Resolution[];
}

export interface Resolution {
  id: number;
  meeting_id: number;
  resolution_no: string;
  title: string;
  description: string;
  status: string;
  votes_for: number;
  votes_against: number;
}

export interface Complaint {
  id: number;
  complaint_no: string;
  society_id: string;
  member_id?: string;
  complainant_name: string;
  category: string;
  description: string;
  status: 'SUBMITTED' | 'UNDER_REVIEW' | 'ASSIGNED' | 'IN_PROGRESS' | 'RESOLVED' | 'CLOSED';
  assigned_to?: string;
  resolution?: string;
  resolved_date?: string;
  created_at: string;
}

export interface SourceCitation {
  document_name: string;
  section?: string;
  page?: number;
  excerpt: string;
  score: number;
  source_url?: string;
}

export interface ChatMessage {
  id?: number;
  sender: 'user' | 'assistant';
  message: string;
  intent?: string;
  confidence?: number;
  sources?: SourceCitation[];
  disclaimer?: string;
  created_at?: string;
}

export interface LegalDocument {
  id: number;
  source_id: string;
  title: string;
  source_type: string;
  jurisdiction: string;
  version_date: string;
  ingestion_status: string;
  review_status: string;
  total_chunks: number;
  source_url?: string;
}

export interface CropLoanApplication {
  id: number;
  application_id: string;
  user_id: number;
  member_id?: string;
  society_id: string;
  applicant_name: string;
  phone?: string;
  aadhaar_masked?: string;
  district: string;
  taluk: string;
  village: string;
  survey_number: string;
  land_area_acres: number;
  existing_loan_amount: number;
  existing_loan_institution?: string;
  requested_amount: number;
  indicative_eligible_amount: number;
  recommended_amount: number;
  sanctioned_amount: number;
  disbursed_amount: number;
  outstanding_balance: number;
  status: string;
  preferred_language: string;
  field_verification_status: string;
  field_verification_notes?: string;
  field_verified_by?: string;
  staff_remarks?: string;
  crop_type: string;
  season: string;
  cultivated_area_acres: number;
  irrigation_type: string;
  documents_count: number;
  verification_status: string;
  requires_human_review: boolean;
  approved_at?: string;
  has_sanction_letter: boolean;
  disbursement_ref?: string;
  submitted_at?: string;
  updated_at?: string;
}

export interface ScaleOfFinanceRule {
  id: number;
  district: string;
  crop_type: string;
  season: string;
  base_amount_per_acre: number;
  irrigation_bonus_percent: number;
  kcc_input_component_percent: number;
  contingency_percent: number;
  max_acreage_cap: number;
  rule_version: string;
  effective_from: string;
  effective_to?: string;
  source_reference: string;
  is_active: boolean;
  created_by?: string;
}

export interface DemoTransactionItem {
  transaction_id: string;
  loan_application_id?: string;
  transaction_type: string;
  amount: number;
  previous_balance: number;
  new_balance: number;
  description: string;
  is_simulated: boolean;
  has_receipt: boolean;
  created_at?: string;
}

export interface DemoBankAccount {
  module_label: string;
  is_demo: boolean;
  account_id: string;
  user_id: number;
  account_holder_name: string;
  bank_name: string;
  ifsc_code: string;
  account_number_masked: string;
  demo_balance: number;
  created_at?: string;
  transactions: DemoTransactionItem[];
}
