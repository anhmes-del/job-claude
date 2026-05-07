export interface User {
  id: number;
  email: string;
  full_name: string;
}

export interface AuthToken {
  access_token: string;
  token_type: string;
  user: User;
}

export interface Evidence {
  id: number;
  title: string;
  source: string;
  project?: string | null;
  role?: string | null;
  file_path?: string | null;
  mime_type?: string | null;
  summary: string;
  tags: string[];
  meta: Record<string, unknown>;
  created_at: string;
  updated_at: string;
}

export interface Achievement {
  id: number;
  evidence_id?: number | null;
  category: string;
  title: string;
  description: string;
  quantification?: string | null;
  impact?: string | null;
  skills: string[];
  weight: number;
}

export interface EvidenceDetail extends Evidence {
  raw_text: string;
  achievements: Achievement[];
}

export interface Job {
  id: number;
  source: string;
  external_id: string;
  title: string;
  company_id?: number | null;
  company_name: string;
  country?: string | null;
  location?: string | null;
  role_family?: string | null;
  seniority?: string | null;
  contract_type?: string | null;
  remote: boolean;
  salary_min?: number | null;
  salary_max?: number | null;
  salary_currency?: string | null;
  salary_period?: string | null;
  description: string;
  requirements: string[];
  responsibilities: string[];
  keywords: string[];
  url?: string | null;
  posted_at?: string | null;
  created_at: string;
  updated_at: string;
}

export interface FitScore {
  id: number;
  job_id: number;
  user_id: number;
  score: number;
  breakdown: {
    coverage: number;
    matched: Record<string, number>;
    missing: string[];
    achievement_bonus: number;
    achievement_categories: Record<string, number>;
    semantic: number;
    weights_total: number;
  };
  explanation: string;
  created_at: string;
  updated_at: string;
}

export interface GeneratedDoc {
  id: number;
  user_id: number;
  job_id?: number | null;
  kind: "resume" | "cover_letter" | "pitch" | "linkedin";
  title: string;
  content_md: string;
  content_html: string;
  created_at: string;
}

export interface StarStory {
  id: number;
  theme: string;
  title: string;
  situation: string;
  task: string;
  action: string;
  result: string;
  keywords: string[];
  created_at: string;
}

export interface SalaryRecord {
  id: number;
  role_family: string;
  seniority: string;
  country: string;
  currency: string;
  period: string;
  p25: number;
  p50: number;
  p75: number;
  source: string;
  sample_size: number;
}

export interface Company {
  id: number;
  name: string;
  kind: string;
  country?: string | null;
  website?: string | null;
  description: string;
  hiring_signal: number;
  financial_signal: number;
  expansion_signal: number;
  risk_signal: number;
  pipeline_mw: number;
}

export interface Application {
  id: number;
  user_id: number;
  job_id: number;
  stage: string;
  notes: string;
  timeline: { at: string; stage: string }[];
  next_action?: string | null;
  next_action_at?: string | null;
  created_at: string;
  updated_at: string;
}

export interface Dashboard {
  pipeline: { stage: string; count: number }[];
  avg_fit: number;
  top_jobs: {
    job_id: number;
    title: string;
    company: string;
    country?: string | null;
    score: number;
    url?: string | null;
  }[];
  evidence_coverage: Record<string, number>;
  salary_trend: { country: string; median_usd: number }[];
  interview_readiness: number;
  leadership_portfolio: { title: string; category: string; impact?: string | null; weight: number }[];
  application_count: number;
  new_jobs_7d: number;
}
