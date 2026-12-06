export type EmailStatus = "confirmed" | "likely" | "unverified";
export type OutreachStatus = "drafted" | "sent" | "replied" | "followup";

export interface UserProfile {
  id?: number;
  education: string[];
  companies: string[];
  skills: string[];
  interests: string[];
  raw_cv_text: string;
  parser_used?: string;
}

export interface Founder {
  id: number;
  startup_id: number;
  name: string;
  role: string;
  college: string;
  past_companies: string[];
  skills: string;
  bio: string;
  source_url: string;
  email: string;
  email_status: EmailStatus;
  email_source: string;
  startup_name: string;
  domain: string;
  sector: string;
  stage: string;
  city: string;
  description?: string;
  why_work_here?: string;
  startup_source_url?: string;
}

export interface MatchItem {
  user_id: number;
  founder_id: number;
  score: number;
  reasons: string[];
  founder: Founder;
}

export interface DraftResponse {
  id: number;
  founder_id: number;
  status: OutreachStatus;
  subject: string;
  body: string;
  valid: boolean;
  violations: string[];
  word_count: number;
  generator: string;
}

export interface OutreachItem {
  id: number;
  founder_id: number;
  subject: string;
  body: string;
  status: OutreachStatus;
  sent_at: string | null;
  notes: string;
  founder_name: string;
  founder_role: string;
  founder_email: string;
  email_status: EmailStatus;
  startup_name: string;
  domain: string;
}
