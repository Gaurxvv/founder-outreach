"use client";

import React, { useEffect, useMemo, useState } from "react";
import {
  ArrowClockwise,
  ArrowRight,
  ArrowUpRight,
  CheckCircle,
  EnvelopeSimple,
  FileArrowUp,
  PaperPlaneTilt,
  ShieldCheck,
  UserCheck,
  Warning,
} from "@phosphor-icons/react";
import { api } from "@/lib/api";
import type {
  DraftResponse,
  EmailStatus,
  Founder,
  MatchItem,
  OutreachItem,
  OutreachStatus,
  UserProfile,
} from "@/lib/types";

type ViewKey = "onboarding" | "ranked" | "founder" | "editor" | "tracker";

const STATUS_BADGE: Record<EmailStatus, string> = {
  confirmed: "border-emerald-700/25 bg-emerald-50 text-emerald-800",
  likely: "border-amber-600/25 bg-amber-50 text-amber-800",
  unverified: "border-zinc-300 bg-zinc-100 text-zinc-600",
};

const OUTREACH_STATUSES: OutreachStatus[] = ["drafted", "sent", "replied", "followup"];

function splitCsv(val: string): string[] {
  return val
    .split(",")
    .map((s) => s.trim())
    .filter(Boolean);
}

export default function HomePage() {
  const [view, setView] = useState<ViewKey>("onboarding");
  const [initialLoading, setInitialLoading] = useState(true);

  // Onboarding state
  const [education, setEducation] = useState("");
  const [companies, setCompanies] = useState("");
  const [skills, setSkills] = useState("");
  const [interests, setInterests] = useState("");
  const [rawCvText, setRawCvText] = useState("");
  const [cvFile, setCvFile] = useState<File | null>(null);
  const [uploadStatus, setUploadStatus] = useState("");
  const [uploadError, setUploadError] = useState("");
  const [savingProfile, setSavingProfile] = useState(false);

  // Ranked matches state
  const [matches, setMatches] = useState<MatchItem[]>([]);
  const [rankingLoading, setRankingLoading] = useState(false);
  const [confirmedOnly, setConfirmedOnly] = useState(false);
  const [sectorFilter, setSectorFilter] = useState("ALL");

  // Founder detail state
  const [selectedFounder, setSelectedFounder] = useState<Founder | null>(null);

  // Email editor state
  const [outreachId, setOutreachId] = useState<number | null>(null);
  const [editorFounder, setEditorFounder] = useState<Founder | null>(null);
  const [editorGenerator, setEditorGenerator] = useState("");
  const [subject, setSubject] = useState("");
  const [body, setBody] = useState("");
  const [confirmUnverifiedSend, setConfirmUnverifiedSend] = useState(false);
  const [validationState, setValidationState] = useState<{
    checked: boolean;
    valid: boolean;
    violations: string[];
  }>({ checked: false, valid: true, violations: [] });
  const [editorNotice, setEditorNotice] = useState("");

  // Tracker state
  const [outreachItems, setOutreachItems] = useState<OutreachItem[]>([]);

  useEffect(() => {
    (async () => {
      try {
        const p = await api<UserProfile | null>("/api/profile");
        if (p) {
          setEducation((p.education || []).join(", "));
          setCompanies((p.companies || []).join(", "));
          setSkills((p.skills || []).join(", "));
          setInterests((p.interests || []).join(", "));
          setRawCvText(p.raw_cv_text || "");
        }
        const m = await api<MatchItem[]>("/api/matches?limit=25");
        if (m.length) setMatches(m);
      } catch {
        // No saved profile yet
      } finally {
        setInitialLoading(false);
      }
    })();
  }, []);

  async function loadTracker() {
    const items = await api<OutreachItem[]>("/api/outreach");
    setOutreachItems(items);
  }

  async function handlePdfUpload() {
    setUploadError("");
    if (!cvFile) {
      setUploadError("Select a PDF file first.");
      return;
    }
    const fd = new FormData();
    fd.append("file", cvFile);
    setUploadStatus("Extracting text via pdfplumber...");
    try {
      const parsed = await api<UserProfile>("/api/profile/upload-pdf", {
        method: "POST",
        body: fd,
      });
      setEducation((parsed.education || []).join(", "));
      setCompanies((parsed.companies || []).join(", "));
      setSkills((parsed.skills || []).join(", "));
      setInterests((parsed.interests || []).join(", "));
      setRawCvText(parsed.raw_cv_text || "");
      setUploadStatus(`Parsed via ${parsed.parser_used}. Review and save on the right.`);
    } catch (err) {
      setUploadStatus("");
      setUploadError((err as Error).message);
    }
  }

  async function handleSaveAndRank(e: React.FormEvent) {
    e.preventDefault();
    setSavingProfile(true);
    setRankingLoading(true);
    try {
      await api("/api/profile", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          education: splitCsv(education),
          companies: splitCsv(companies),
          skills: splitCsv(skills),
          interests: splitCsv(interests),
          raw_cv_text: rawCvText,
        }),
      });
      const ranked = await api<MatchItem[]>("/api/matches/rank?top_k=25", { method: "POST" });
      setMatches(ranked);
      setView("ranked");
    } finally {
      setSavingProfile(false);
      setRankingLoading(false);
    }
  }

  async function handleOpenFounder(founderId: number) {
    const f = await api<Founder>(`/api/founders/${founderId}`);
    setSelectedFounder(f);
    setView("founder");
  }

  async function handleDraftEmail(founder: Founder) {
    const res = await api<DraftResponse>("/api/outreach/draft", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ founder_id: founder.id, use_llm: true }),
    });
    setOutreachId(res.id);
    setEditorFounder(founder);
    setEditorGenerator(res.generator);
    setSubject(res.subject);
    setBody(res.body);
    setValidationState({ checked: true, valid: res.valid, violations: res.violations });
    setConfirmUnverifiedSend(false);
    setEditorNotice("");
    setView("editor");
  }

  async function handleValidate() {
    if (!editorFounder) return;
    const res = await api<{ valid: boolean; violations: string[] }>("/api/outreach/validate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ founder_id: editorFounder.id, body }),
    });
    setValidationState({ checked: true, valid: res.valid, violations: res.violations });
  }

  async function handleSaveDraft() {
    if (!outreachId) return;
    await api(`/api/outreach/${outreachId}`, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ subject, body }),
    });
    setEditorNotice("Draft saved.");
  }

  async function handleSend(dryRun: boolean, forceConfirm = false) {
    if (!outreachId) return;
    await api(`/api/outreach/${outreachId}`, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ subject, body }),
    });

    if (dryRun) {
      try {
        const res = await api<{ delivered_to: string }>(`/api/outreach/${outreachId}/send`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ dry_run: true }),
        });
        setEditorNotice(`Marked as SENT (${res.delivered_to}).`);
        await loadTracker();
        setView("tracker");
      } catch (err) {
        setEditorNotice(`Dry run failed: ${(err as Error).message}`);
      }
      return;
    }

    if (editorFounder && editorFounder.email_status !== "confirmed" && !forceConfirm) {
      setConfirmUnverifiedSend(true);
      return;
    }

    const toAddr = (editorFounder?.email || "").trim();
    const mailtoUrl = `mailto:${encodeURIComponent(toAddr)}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`;
    window.open(mailtoUrl, "_blank") || (window.location.href = mailtoUrl);
    setConfirmUnverifiedSend(false);
    setEditorNotice(
      toAddr
        ? `Opened your mail app with To: ${toAddr}, subject, and body pre-filled.`
        : "Opened your mail app with subject and body pre-filled."
    );
  }

  async function handleUpdateOutreach(id: number, status?: OutreachStatus, notes?: string) {
    const payload: { status?: OutreachStatus; notes?: string } = {};
    if (status !== undefined) payload.status = status;
    if (notes !== undefined) payload.notes = notes;
    await api(`/api/outreach/${id}`, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    if (status !== undefined) await loadTracker();
  }

  const sectors = useMemo(() => {
    const set = new Set(matches.map((m) => m.founder.sector).filter(Boolean));
    return ["ALL", ...Array.from(set)];
  }, [matches]);

  const filteredMatches = useMemo(() => {
    return matches
      .filter((m) => (!confirmedOnly ? true : m.founder.email_status === "confirmed"))
      .filter((m) => (sectorFilter === "ALL" ? true : m.founder.sector === sectorFilter));
  }, [matches, confirmedOnly, sectorFilter]);

  const wordCount = useMemo(() => {
    const t = body.trim();
    return t ? t.split(/\s+/).length : 0;
  }, [body]);

  return (
    <div className="min-h-[100dvh] bg-zinc-50 text-zinc-900">
      {/* Single-line Navigation (64px height) */}
      <header className="sticky top-0 z-20 h-16 border-b border-zinc-200 bg-white/95 backdrop-blur">
        <div className="mx-auto flex h-full max-w-7xl items-center justify-between gap-4 px-5">
          <div className="flex items-center">
            <span className="text-base font-semibold tracking-tight text-zinc-900">
              Founder Outreach
            </span>
          </div>

          <nav className="flex items-center gap-1 overflow-x-auto">
            {(
              [
                ["onboarding", "Profile"],
                ["ranked", "Matches"],
                ["founder", "Founder"],
                ["editor", "Draft"],
                ["tracker", "Tracker"],
              ] as [ViewKey, string][]
            ).map(([key, label], index) => (
              <button
                key={key}
                onClick={() => {
                  setView(key);
                  if (key === "tracker") loadTracker();
                }}
                className={`whitespace-nowrap rounded-lg px-3 py-1.5 text-sm font-medium transition active:translate-y-[1px] ${
                  view === key
                    ? "bg-emerald-700 text-white"
                    : "text-zinc-600 hover:bg-zinc-100 hover:text-zinc-900"
                }`}
              >
                <span className="mr-1.5 font-mono text-xs opacity-75">{index + 1}.</span>
                {label}
              </button>
            ))}
          </nav>
        </div>
      </header>

      <main className="mx-auto max-w-7xl px-5 py-8">
        {/* Screen 1: Onboarding (Asymmetric 12-col split) */}
        {view === "onboarding" && (
          <section className="grid grid-cols-1 gap-8 lg:grid-cols-12">
            <div className="space-y-5 lg:col-span-4">
              <div>
                <p className="font-mono text-xs uppercase tracking-wider text-emerald-700">
                  Step 01 · Candidate Profile
                </p>
                <h1 className="mt-2 text-2xl font-semibold tracking-tight text-zinc-900">
                  Import your CV or enter your background
                </h1>
                <p className="mt-2 text-sm leading-relaxed text-zinc-600">
                  Your education, past companies, and skills are matched transparently against 126
                  Indian startup founders. Every outreach claim is locked to these stored facts.
                </p>
              </div>

              <div className="rounded-lg border border-zinc-200 bg-white p-4">
                <label
                  htmlFor="cv-upload-input"
                  className="block text-sm font-medium text-zinc-900"
                >
                  Resume PDF
                </label>
                <p className="mt-0.5 text-xs text-zinc-500">
                  Extracted locally via pdfplumber and structured JSON.
                </p>
                <input
                  id="cv-upload-input"
                  type="file"
                  accept=".pdf"
                  onChange={(e) => setCvFile(e.target.files?.[0] || null)}
                  className="mt-3 block w-full text-xs text-zinc-600 file:mr-3 file:rounded-md file:border file:border-zinc-300 file:bg-zinc-100 file:px-3 file:py-1.5 file:text-xs file:font-medium file:text-zinc-800 hover:file:bg-zinc-200"
                />
                <button
                  type="button"
                  onClick={handlePdfUpload}
                  className="mt-3 inline-flex items-center gap-1.5 rounded-lg border border-zinc-300 bg-white px-3.5 py-1.5 text-sm font-medium text-zinc-900 transition hover:bg-zinc-100 active:translate-y-[1px]"
                >
                  <FileArrowUp size={16} weight="regular" />
                  Extract PDF
                </button>
                {uploadStatus && (
                  <p className="mt-2 text-xs text-emerald-700">{uploadStatus}</p>
                )}
                {uploadError && (
                  <p className="mt-2 text-xs text-rose-700">{uploadError}</p>
                )}
              </div>
            </div>

            <form
              onSubmit={handleSaveAndRank}
              className="rounded-lg border border-zinc-200 bg-white p-6 lg:col-span-8"
            >
              <div className="grid grid-cols-1 gap-5 md:grid-cols-2">
                <div className="flex flex-col gap-1.5">
                  <label htmlFor="inp-education" className="text-sm font-medium text-zinc-900">
                    Education
                  </label>
                  <input
                    id="inp-education"
                    type="text"
                    value={education}
                    onChange={(e) => setEducation(e.target.value)}
                    placeholder="IIT Bombay, BITS Pilani"
                    className="rounded-lg border border-zinc-300 bg-white px-3 py-2 text-sm text-zinc-900 placeholder:text-zinc-400 focus:border-emerald-700 focus:outline-none focus:ring-2 focus:ring-emerald-700/15"
                  />
                  <span className="text-xs text-zinc-500">Comma-separated institutions</span>
                </div>

                <div className="flex flex-col gap-1.5">
                  <label htmlFor="inp-companies" className="text-sm font-medium text-zinc-900">
                    Past Companies
                  </label>
                  <input
                    id="inp-companies"
                    type="text"
                    value={companies}
                    onChange={(e) => setCompanies(e.target.value)}
                    placeholder="Flipkart, Microsoft"
                    className="rounded-lg border border-zinc-300 bg-white px-3 py-2 text-sm text-zinc-900 placeholder:text-zinc-400 focus:border-emerald-700 focus:outline-none focus:ring-2 focus:ring-emerald-700/15"
                  />
                  <span className="text-xs text-zinc-500">Used for shared-company hooks</span>
                </div>

                <div className="flex flex-col gap-1.5">
                  <label htmlFor="inp-skills" className="text-sm font-medium text-zinc-900">
                    Technical & Domain Skills
                  </label>
                  <input
                    id="inp-skills"
                    type="text"
                    value={skills}
                    onChange={(e) => setSkills(e.target.value)}
                    placeholder="Python, LLMs, Distributed Systems"
                    className="rounded-lg border border-zinc-300 bg-white px-3 py-2 text-sm text-zinc-900 placeholder:text-zinc-400 focus:border-emerald-700 focus:outline-none focus:ring-2 focus:ring-emerald-700/15"
                  />
                  <span className="text-xs text-zinc-500">Comma-separated skills</span>
                </div>

                <div className="flex flex-col gap-1.5">
                  <label htmlFor="inp-interests" className="text-sm font-medium text-zinc-900">
                    Target Sectors
                  </label>
                  <input
                    id="inp-interests"
                    type="text"
                    value={interests}
                    onChange={(e) => setInterests(e.target.value)}
                    placeholder="AI/DevTools, Fintech, SaaS"
                    className="rounded-lg border border-zinc-300 bg-white px-3 py-2 text-sm text-zinc-900 placeholder:text-zinc-400 focus:border-emerald-700 focus:outline-none focus:ring-2 focus:ring-emerald-700/15"
                  />
                  <span className="text-xs text-zinc-500">AI/DevTools, Fintech, SaaS, Climate/EV</span>
                </div>

                <div className="flex flex-col gap-1.5 md:col-span-2">
                  <label htmlFor="inp-raw-cv" className="text-sm font-medium text-zinc-900">
                    Raw CV / Bio Summary
                  </label>
                  <textarea
                    id="inp-raw-cv"
                    rows={5}
                    value={rawCvText}
                    onChange={(e) => setRawCvText(e.target.value)}
                    placeholder="Paste your experience summary for semantic matching..."
                    className="rounded-lg border border-zinc-300 bg-white px-3 py-2 text-sm text-zinc-900 placeholder:text-zinc-400 focus:border-emerald-700 focus:outline-none focus:ring-2 focus:ring-emerald-700/15"
                  />
                  <span className="text-xs text-zinc-500">
                    Embedded with all-MiniLM-L6-v2 for semantic similarity scoring
                  </span>
                </div>
              </div>

              <div className="mt-6 flex items-center justify-end border-t border-zinc-200 pt-4">
                <button
                  type="submit"
                  disabled={savingProfile}
                  className="inline-flex items-center gap-2 rounded-lg bg-emerald-700 px-5 py-2.5 text-sm font-medium text-white transition hover:bg-emerald-800 active:translate-y-[1px] disabled:opacity-60"
                >
                  {savingProfile ? "Ranking..." : "Save & Rank"}
                  <ArrowRight size={16} weight="regular" />
                </button>
              </div>
            </form>
          </section>
        )}

        {/* Screen 2: Ranked Matches (Divide-y Editorial Directory) */}
        {view === "ranked" && (
          <section className="space-y-5">
            <div className="flex flex-wrap items-end justify-between gap-4 border-b border-zinc-200 pb-4">
              <div>
                <p className="font-mono text-xs uppercase tracking-wider text-emerald-700">
                  Step 02 · Ranked Directory
                </p>
                <h1 className="mt-1 text-2xl font-semibold tracking-tight text-zinc-900">
                  Top Founder Matches
                </h1>
                <p className="mt-0.5 text-sm text-zinc-600">
                  Showing <span className="font-mono tabular-nums">{filteredMatches.length}</span>{" "}
                  of <span className="font-mono tabular-nums">{matches.length}</span> ranked founders
                </p>
              </div>

              <div className="flex flex-wrap items-center gap-2.5">
                <label className="inline-flex cursor-pointer items-center gap-2 rounded-lg border border-zinc-300 bg-white px-3 py-1.5 text-sm text-zinc-800">
                  <input
                    type="checkbox"
                    checked={confirmedOnly}
                    onChange={(e) => setConfirmedOnly(e.target.checked)}
                    className="accent-emerald-700"
                  />
                  Confirmed emails only
                </label>

                <select
                  value={sectorFilter}
                  onChange={(e) => setSectorFilter(e.target.value)}
                  className="rounded-lg border border-zinc-300 bg-white px-3 py-1.5 text-sm text-zinc-800 focus:border-emerald-700 focus:outline-none"
                >
                  {sectors.map((s) => (
                    <option key={s} value={s}>
                      {s === "ALL" ? "All Sectors" : s}
                    </option>
                  ))}
                </select>

                <button
                  onClick={async () => {
                    setRankingLoading(true);
                    try {
                      const ranked = await api<MatchItem[]>("/api/matches/rank?top_k=25", {
                        method: "POST",
                      });
                      setMatches(ranked);
                    } finally {
                      setRankingLoading(false);
                    }
                  }}
                  className="inline-flex items-center gap-1.5 rounded-lg border border-zinc-300 bg-white px-3 py-1.5 text-sm font-medium text-zinc-800 transition hover:bg-zinc-100 active:translate-y-[1px]"
                >
                  <ArrowClockwise size={15} weight="regular" />
                  Re-rank
                </button>
              </div>
            </div>

            {initialLoading || rankingLoading ? (
              <div className="divide-y divide-zinc-200 rounded-lg border border-zinc-200 bg-white">
                {[1, 2, 3, 4].map((n) => (
                  <div key={n} className="animate-pulse p-5">
                    <div className="h-4 w-1/3 rounded bg-zinc-200" />
                    <div className="mt-2 h-3 w-1/2 rounded bg-zinc-100" />
                  </div>
                ))}
              </div>
            ) : filteredMatches.length === 0 ? (
              <div className="rounded-lg border border-zinc-200 bg-white p-8 text-center">
                <p className="text-sm font-medium text-zinc-900">No matches to display</p>
                <p className="mt-1 text-sm text-zinc-500">
                  Save your profile on Step 1 or clear your active filters.
                </p>
              </div>
            ) : (
              <div className="divide-y divide-zinc-200 rounded-lg border border-zinc-200 bg-white">
                {filteredMatches.map((m, idx) => {
                  const f = m.founder;
                  return (
                    <div
                      key={f.id}
                      className="flex flex-wrap items-start justify-between gap-4 p-5 transition hover:bg-zinc-50/70"
                    >
                      <div className="max-w-2xl space-y-1.5">
                        <div className="flex flex-wrap items-baseline gap-2">
                          <span className="font-mono text-xs text-zinc-400 tabular-nums">
                            {String(idx + 1).padStart(2, "0")}
                          </span>
                          <span className="text-base font-semibold text-zinc-900">{f.name}</span>
                          <span className="text-sm text-zinc-600">
                            {f.role} · <strong className="font-medium text-zinc-900">{f.startup_name}</strong>
                          </span>
                        </div>
                        <div className="text-xs text-zinc-500">
                          {f.sector} · {f.stage} · {f.city} · {f.college}
                        </div>
                        <div className="flex flex-wrap gap-1.5 pt-1">
                          {m.reasons.map((r, i) => (
                            <span
                              key={i}
                              className="rounded-md border border-emerald-700/20 bg-emerald-50 px-2 py-0.5 text-xs text-emerald-900"
                            >
                              {r}
                            </span>
                          ))}
                        </div>
                      </div>

                      <div className="flex flex-col items-end gap-2.5">
                        <div className="flex items-center gap-2">
                          <span className="rounded-md border border-zinc-200 bg-zinc-100 px-2 py-0.5 font-mono text-xs font-medium text-zinc-800 tabular-nums">
                            {m.score} pts
                          </span>
                          <span
                            className={`rounded-md border px-2 py-0.5 text-xs font-medium ${STATUS_BADGE[f.email_status]}`}
                          >
                            {f.email_status}
                          </span>
                        </div>
                        <div className="flex gap-2">
                          <button
                            onClick={() => handleOpenFounder(f.id)}
                            className="rounded-lg border border-zinc-300 bg-white px-3 py-1.5 text-xs font-medium text-zinc-800 transition hover:bg-zinc-100 active:translate-y-[1px]"
                          >
                            View Profile
                          </button>
                          <button
                            onClick={() => handleDraftEmail(f)}
                            className="inline-flex items-center gap-1.5 rounded-lg bg-emerald-700 px-3 py-1.5 text-xs font-medium text-white transition hover:bg-emerald-800 active:translate-y-[1px]"
                          >
                            <EnvelopeSimple size={14} weight="regular" />
                            Draft Email
                          </button>
                        </div>
                      </div>
                    </div>
                  );
                })}
              </div>
            )}
          </section>
        )}

        {/* Screen 3: Founder Profile (2-column dossier) */}
        {view === "founder" && (
          <section>
            {!selectedFounder ? (
              <div className="rounded-lg border border-zinc-200 bg-white p-8 text-center">
                <p className="text-sm font-medium text-zinc-900">No founder selected</p>
                <p className="mt-1 text-sm text-zinc-500">
                  Choose a founder from Ranked Matches to inspect their dossier.
                </p>
              </div>
            ) : (
              <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
                <div className="space-y-6 rounded-lg border border-zinc-200 bg-white p-6 lg:col-span-8">
                  <div className="flex flex-wrap items-start justify-between gap-4 border-b border-zinc-200 pb-4">
                    <div>
                      <p className="font-mono text-xs uppercase tracking-wider text-emerald-700">
                        {selectedFounder.sector} · {selectedFounder.stage}
                      </p>
                      <h1 className="mt-1 text-2xl font-semibold tracking-tight text-zinc-900">
                        {selectedFounder.name}
                      </h1>
                      <p className="mt-0.5 text-sm text-zinc-600">
                        {selectedFounder.role} at{" "}
                        <strong className="font-medium text-zinc-900">
                          {selectedFounder.startup_name}
                        </strong>{" "}
                        · {selectedFounder.city}
                      </p>
                    </div>
                    <button
                      onClick={() => handleDraftEmail(selectedFounder)}
                      className="inline-flex items-center gap-1.5 rounded-lg bg-emerald-700 px-4 py-2 text-sm font-medium text-white transition hover:bg-emerald-800 active:translate-y-[1px]"
                    >
                      <EnvelopeSimple size={16} weight="regular" />
                      Draft Email
                    </button>
                  </div>

                  <div className="space-y-4 text-sm leading-relaxed text-zinc-700">
                    <div>
                      <h2 className="text-xs font-semibold uppercase tracking-wider text-zinc-500">
                        Founder Bio
                      </h2>
                      <p className="mt-1">{selectedFounder.bio}</p>
                    </div>

                    <div className="border-t border-zinc-200 pt-4">
                      <h2 className="text-xs font-semibold uppercase tracking-wider text-zinc-500">
                        About {selectedFounder.startup_name}
                      </h2>
                      <p className="mt-1">{selectedFounder.description}</p>
                      <p className="mt-3 rounded-lg border border-zinc-200 bg-zinc-50 p-3 text-zinc-800">
                        <strong>Why work here:</strong> {selectedFounder.why_work_here}
                      </p>
                    </div>
                  </div>
                </div>

                <aside className="space-y-4 rounded-lg border border-zinc-200 bg-white p-5 lg:col-span-4">
                  <h2 className="text-xs font-semibold uppercase tracking-wider text-zinc-500">
                    Verified Facts
                  </h2>
                  <dl className="divide-y divide-zinc-200 text-sm">
                    <div className="py-2.5">
                      <dt className="text-xs text-zinc-500">Email</dt>
                      <dd className="mt-1 flex flex-wrap items-center gap-2 font-mono text-xs text-zinc-900">
                        <span>{selectedFounder.email || "N/A"}</span>
                        <span
                          className={`rounded-md border px-2 py-0.5 font-sans text-xs font-medium ${STATUS_BADGE[selectedFounder.email_status]}`}
                        >
                          {selectedFounder.email_status}
                        </span>
                      </dd>
                      <dd className="mt-0.5 text-xs text-zinc-500">
                        Source: {selectedFounder.email_source || "n/a"}
                      </dd>
                    </div>
                    <div className="py-2.5">
                      <dt className="text-xs text-zinc-500">College</dt>
                      <dd className="mt-0.5 font-medium text-zinc-900">
                        {selectedFounder.college}
                      </dd>
                    </div>
                    <div className="py-2.5">
                      <dt className="text-xs text-zinc-500">Past Companies</dt>
                      <dd className="mt-0.5 text-zinc-800">
                        {selectedFounder.past_companies?.join(", ") || "None listed"}
                      </dd>
                    </div>
                    <div className="py-2.5">
                      <dt className="text-xs text-zinc-500">Skills</dt>
                      <dd className="mt-0.5 text-zinc-800">{selectedFounder.skills}</dd>
                    </div>
                    <div className="pt-3">
                      <dt className="text-xs text-zinc-500">Public Sources</dt>
                      <dd className="mt-1.5 flex flex-col gap-1.5 text-xs">
                        <a
                          href={selectedFounder.source_url}
                          target="_blank"
                          rel="noreferrer"
                          className="inline-flex items-center gap-1 text-emerald-700 hover:underline"
                        >
                          Founder source <ArrowUpRight size={13} />
                        </a>
                        {selectedFounder.startup_source_url && (
                          <a
                            href={selectedFounder.startup_source_url}
                            target="_blank"
                            rel="noreferrer"
                            className="inline-flex items-center gap-1 text-emerald-700 hover:underline"
                          >
                            Startup source <ArrowUpRight size={13} />
                          </a>
                        )}
                      </dd>
                    </div>
                  </dl>
                </aside>
              </div>
            )}
          </section>
        )}

        {/* Screen 4: Email Editor (8/4 split) */}
        {view === "editor" && (
          <section className="grid grid-cols-1 gap-6 lg:grid-cols-12">
            <div className="space-y-4 rounded-lg border border-zinc-200 bg-white p-6 lg:col-span-8">
              <div className="flex flex-wrap items-center justify-between gap-2 border-b border-zinc-200 pb-4">
                <div>
                  <p className="font-mono text-xs uppercase tracking-wider text-emerald-700">
                    Step 04 · Grounded Draft
                  </p>
                  <h1 className="mt-1 text-xl font-semibold text-zinc-900">Email Editor</h1>
                </div>
                <span className="rounded-md border border-zinc-200 bg-zinc-100 px-2.5 py-1 font-mono text-xs text-zinc-800 tabular-nums">
                  {wordCount} words
                </span>
              </div>

              <div className="space-y-4">
                <div className="flex flex-col gap-1.5">
                  <label htmlFor="editor-subject" className="text-sm font-medium text-zinc-900">
                    Subject
                  </label>
                  <input
                    id="editor-subject"
                    type="text"
                    value={subject}
                    onChange={(e) => setSubject(e.target.value)}
                    className="rounded-lg border border-zinc-300 bg-white px-3 py-2 text-sm text-zinc-900 focus:border-emerald-700 focus:outline-none focus:ring-2 focus:ring-emerald-700/15"
                  />
                </div>

                <div className="flex flex-col gap-1.5">
                  <label htmlFor="editor-body" className="text-sm font-medium text-zinc-900">
                    Body
                  </label>
                  <textarea
                    id="editor-body"
                    rows={10}
                    value={body}
                    onChange={(e) => setBody(e.target.value)}
                    className="rounded-lg border border-zinc-300 bg-white px-3 py-2 text-sm leading-relaxed text-zinc-900 focus:border-emerald-700 focus:outline-none focus:ring-2 focus:ring-emerald-700/15"
                  />
                  <span className="text-xs text-zinc-500">
                    Target ~100 words, one specific hook, one clear ask.
                  </span>
                </div>
              </div>

              {validationState.checked && (
                <div
                  className={`flex items-center gap-2 rounded-lg border p-3 text-xs ${
                    validationState.valid
                      ? "border-emerald-700/25 bg-emerald-50 text-emerald-900"
                      : "border-rose-600/25 bg-rose-50 text-rose-900"
                  }`}
                >
                  {validationState.valid ? (
                    <>
                      <CheckCircle size={16} className="shrink-0 text-emerald-700" />
                      <span>
                        Fact-check passed: all mentioned companies and colleges exist in stored
                        facts.
                      </span>
                    </>
                  ) : (
                    <>
                      <Warning size={16} className="shrink-0 text-rose-700" />
                      <span>Fact-check failed: {validationState.violations.join(" | ")}</span>
                    </>
                  )}
                </div>
              )}

              {confirmUnverifiedSend && editorFounder && (
                <div className="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-amber-600/30 bg-amber-50 p-3 text-xs text-amber-950">
                  <div className="flex items-center gap-2">
                    <Warning size={16} className="shrink-0 text-amber-700" />
                    <span>
                      <code>{editorFounder.email}</code> is{" "}
                      <strong>{editorFounder.email_status}</strong> and is not yet confirmed. Do you
                      still want to open your mail app with this address?
                    </span>
                  </div>
                  <div className="flex gap-2">
                    <button
                      onClick={() => setConfirmUnverifiedSend(false)}
                      className="rounded-md border border-zinc-300 bg-white px-2.5 py-1 text-xs font-medium text-zinc-800 hover:bg-zinc-100"
                    >
                      Cancel
                    </button>
                    <button
                      onClick={() => handleSend(false, true)}
                      className="rounded-md bg-amber-700 px-2.5 py-1 text-xs font-medium text-white hover:bg-amber-800"
                    >
                      Confirm & Open Mail
                    </button>
                  </div>
                </div>
              )}

              {editorNotice && (
                <div className="rounded-lg border border-zinc-200 bg-zinc-100 p-3 text-xs text-zinc-800">
                  {editorNotice}
                </div>
              )}

              <div className="flex flex-wrap gap-2.5 border-t border-zinc-200 pt-4">
                <button
                  onClick={handleValidate}
                  className="inline-flex items-center gap-1.5 rounded-lg border border-zinc-300 bg-white px-3.5 py-2 text-sm font-medium text-zinc-800 transition hover:bg-zinc-100 active:translate-y-[1px]"
                >
                  <ShieldCheck size={16} />
                  Validate
                </button>
                <button
                  onClick={handleSaveDraft}
                  className="rounded-lg border border-zinc-300 bg-white px-3.5 py-2 text-sm font-medium text-zinc-800 transition hover:bg-zinc-100 active:translate-y-[1px]"
                >
                  Save Draft
                </button>
                <button
                  onClick={() => handleSend(false)}
                  className="inline-flex items-center gap-1.5 rounded-lg bg-emerald-700 px-4 py-2 text-sm font-medium text-white transition hover:bg-emerald-800 active:translate-y-[1px]"
                >
                  <PaperPlaneTilt size={16} />
                  Send
                </button>
                <button
                  onClick={() => handleSend(true)}
                  className="inline-flex items-center gap-1.5 rounded-lg border border-zinc-300 bg-zinc-50 px-3.5 py-2 text-sm font-medium text-zinc-700 transition hover:bg-zinc-100 active:translate-y-[1px]"
                >
                  <UserCheck size={16} />
                  Dry Run
                </button>
              </div>
            </div>

            <aside className="space-y-4 lg:col-span-4">
              {editorFounder && (
                <div className="rounded-lg border border-zinc-200 bg-white p-4 text-xs text-zinc-700">
                  <p className="font-semibold text-zinc-900">Recipient</p>
                  <p className="mt-1.5 font-mono text-zinc-900">{editorFounder.email}</p>
                  <p className="mt-1 text-zinc-500">
                    Status:{" "}
                    <span
                      className={`inline-block rounded border px-1.5 py-0.5 text-[11px] font-medium ${STATUS_BADGE[editorFounder.email_status]}`}
                    >
                      {editorFounder.email_status}
                    </span>
                  </p>
                </div>
              )}

              {editorFounder && editorFounder.email_status !== "confirmed" && (
                <div className="flex items-start gap-2 rounded-lg border border-amber-600/25 bg-amber-50 p-4 text-xs leading-relaxed text-amber-950">
                  <Warning size={16} className="mt-0.5 shrink-0 text-amber-700" />
                  <div>
                    <p className="font-semibold">Unconfirmed Email</p>
                    <p className="mt-1">
                      This address is marked <strong>{editorFounder.email_status}</strong> (
                      {editorFounder.email_source}). You will be asked to confirm before opening
                      your mail app.
                    </p>
                  </div>
                </div>
              )}

              <div className="rounded-lg border border-zinc-200 bg-white p-4 text-xs text-zinc-600">
                <p className="font-semibold text-zinc-900">Draft Metadata</p>
                <p className="mt-1.5">
                  {outreachId
                    ? `Outreach #${outreachId} · ${editorFounder?.name} (${editorFounder?.startup_name})`
                    : "No draft selected yet."}
                </p>
                {editorGenerator && <p className="mt-1 font-mono">Generator: {editorGenerator}</p>}
              </div>
            </aside>
          </section>
        )}

        {/* Screen 5: Outreach Tracker */}
        {view === "tracker" && (
          <section className="space-y-5">
            <div className="flex items-end justify-between border-b border-zinc-200 pb-4">
              <div>
                <p className="font-mono text-xs uppercase tracking-wider text-emerald-700">
                  Step 05 · Pipeline
                </p>
                <h1 className="mt-1 text-2xl font-semibold tracking-tight text-zinc-900">
                  Outreach Tracker
                </h1>
              </div>
              <button
                onClick={loadTracker}
                className="inline-flex items-center gap-1.5 rounded-lg border border-zinc-300 bg-white px-3 py-1.5 text-sm font-medium text-zinc-800 transition hover:bg-zinc-100 active:translate-y-[1px]"
              >
                <ArrowClockwise size={15} />
                Refresh
              </button>
            </div>

            <div className="grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-4">
              {OUTREACH_STATUSES.map((st) => {
                const colItems = outreachItems.filter((i) => i.status === st);
                return (
                  <div
                    key={st}
                    className="min-h-[280px] rounded-lg border border-zinc-200 bg-white p-3.5"
                  >
                    <div className="mb-3 flex items-center justify-between border-b border-zinc-100 pb-2">
                      <h2 className="font-mono text-xs font-semibold uppercase tracking-wider text-zinc-600">
                        {st}
                      </h2>
                      <span className="font-mono text-xs text-zinc-500 tabular-nums">
                        {colItems.length}
                      </span>
                    </div>
                    <div className="space-y-2.5">
                      {colItems.length === 0 ? (
                        <p className="py-4 text-center text-xs text-zinc-400">No items</p>
                      ) : (
                        colItems.map((item) => (
                          <div
                            key={item.id}
                            className="space-y-2 rounded-lg border border-zinc-200 bg-zinc-50 p-3 text-xs"
                          >
                            <div className="font-semibold text-zinc-900">
                              {item.founder_name}{" "}
                              <span className="font-normal text-zinc-500">
                                ({item.startup_name})
                              </span>
                            </div>
                            <div className="text-zinc-600">{item.subject}</div>
                            <select
                              value={item.status}
                              onChange={(e) =>
                                handleUpdateOutreach(item.id, e.target.value as OutreachStatus)
                              }
                              className="w-full rounded-md border border-zinc-300 bg-white px-2 py-1 text-xs text-zinc-800 focus:border-emerald-700 focus:outline-none"
                            >
                              {OUTREACH_STATUSES.map((s) => (
                                <option key={s} value={s}>
                                  {s}
                                </option>
                              ))}
                            </select>
                            <textarea
                              rows={2}
                              defaultValue={item.notes || ""}
                              placeholder="Add follow-up notes..."
                              onBlur={(e) =>
                                handleUpdateOutreach(item.id, undefined, e.target.value)
                              }
                              className="w-full rounded-md border border-zinc-300 bg-white px-2 py-1 text-xs text-zinc-800 placeholder:text-zinc-400 focus:border-emerald-700 focus:outline-none"
                            />
                          </div>
                        ))
                      )}
                    </div>
                  </div>
                );
              })}
            </div>
          </section>
        )}
      </main>
    </div>
  );
}
