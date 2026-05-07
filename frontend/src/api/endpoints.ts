import { api } from "./client";
import type {
  Application,
  AuthToken,
  Company,
  Dashboard,
  Evidence,
  EvidenceDetail,
  FitScore,
  GeneratedDoc,
  Job,
  SalaryRecord,
  StarStory,
} from "@/types/api";

export const auth = {
  login: (email: string, password: string) =>
    api.post<AuthToken>("/auth/login", { email, password }),
  register: (email: string, password: string, full_name: string) =>
    api.post<AuthToken>("/auth/register", { email, password, full_name }),
};

export const evidence = {
  list: () => api.get<Evidence[]>("/evidence"),
  get: (id: number) => api.get<EvidenceDetail>(`/evidence/${id}`),
  create: (body: { title: string; raw_text: string; project?: string; role?: string; tags?: string[] }) =>
    api.post<EvidenceDetail>("/evidence", body),
  upload: (file: File, fields: { title?: string; project?: string; role?: string }) => {
    const f = new FormData();
    f.set("file", file);
    if (fields.title) f.set("title", fields.title);
    if (fields.project) f.set("project", fields.project);
    if (fields.role) f.set("role", fields.role);
    return api.upload<EvidenceDetail>("/evidence/upload", f);
  },
  remove: (id: number) => api.del<void>(`/evidence/${id}`),
  search: (query: string, limit = 8) =>
    api.post<{ query: string; results: Array<{ chunk_id: number; evidence_id: number; seq: number; content: string; similarity: number; title: string }> }>(
      "/evidence/search",
      { query, limit }
    ),
};

export const jobs = {
  list: () => api.get<Job[]>("/jobs"),
  get: (id: number) => api.get<Job>(`/jobs/${id}`),
  search: (q: Partial<{ role: string; country: string; company: string; remote: boolean; keyword: string; salary_min: number; limit: number; offset: number }>) =>
    api.post<Job[]>("/jobs/search", q),
  scrape: (body: { sources: string[]; role: string; countries: string[]; max_per_source?: number }) =>
    api.post<{ status: string }>("/jobs/scrape", body),
  create: (body: { source: string; external_id: string; title: string; company_name?: string; description?: string; country?: string; keywords?: string[] }) =>
    api.post<Job>("/jobs", body),
  remove: (id: number) => api.del<void>(`/jobs/${id}`),
};

export const fit = {
  score: (job_id: number) => api.post<FitScore>("/fit/score", { job_id }),
  get: (job_id: number) => api.get<FitScore>(`/fit/job/${job_id}`),
  top: (limit = 10) => api.get<FitScore[]>(`/fit/top?limit=${limit}`),
};

export const resume = {
  list: () => api.get<GeneratedDoc[]>("/resume"),
  generate: (body: { kind: GeneratedDoc["kind"]; job_id?: number; target_role?: string; tone?: string; language?: string }) =>
    api.post<GeneratedDoc>("/resume/generate", body),
  get: (id: number) => api.get<GeneratedDoc>(`/resume/${id}`),
};

export const interview = {
  list: () => api.get<StarStory[]>("/interview"),
  star: (theme: string, job_id?: number) => api.post<StarStory>("/interview/star", { theme, job_id }),
};

export const salary = {
  list: () => api.get<SalaryRecord[]>("/salary"),
};

export const companies = {
  list: () => api.get<Company[]>("/companies"),
  get: (id: number) => api.get<Company>(`/companies/${id}`),
  refresh: (id: number) => api.post<Company>(`/companies/${id}/refresh`),
};

export const applications = {
  list: () => api.get<Application[]>("/applications"),
  create: (body: { job_id: number; stage?: string; notes?: string }) =>
    api.post<Application>("/applications", body),
  patch: (id: number, body: Partial<{ stage: string; notes: string; next_action: string }>) =>
    api.patch<Application>(`/applications/${id}`, body),
  remove: (id: number) => api.del<void>(`/applications/${id}`),
};

export const dashboard = {
  overview: () => api.get<Dashboard>("/dashboard"),
};
