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
