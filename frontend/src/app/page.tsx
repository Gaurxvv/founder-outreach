"use client";

import React, { useEffect, useMemo, useState } from "react";
import {
  AlertTriangle,
  CheckCircle2,
  ExternalLink,
  FileUp,
  Mail,
  RefreshCw,
  Send,
  ShieldCheck,
  Sparkles,
  UserCheck,
} from "lucide-react";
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
  confirmed: "bg-emerald-500/15 text-emerald-300 border-emerald-500/40",
  likely: "bg-amber-500/15 text-amber-300 border-amber-500/40",
  unverified: "bg-slate-500/15 text-slate-300 border-slate-500/40",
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
  const [dbStats, setDbStats] = useState<string>("Connecting...");

  // Onboarding state
  const [education, setEducation] = useState("");
  const [companies, setCompanies] = useState("");
  const [skills, setSkills] = useState("");
  const [interests, setInterests] = useState("");
  const [rawCvText, setRawCvText] = useState("");
  const [cvFile, setCvFile] = useState<File | null>(null);
  const [uploadStatus, setUploadStatus] = useState("");
  const [savingProfile, setSavingProfile] = useState(false);

  // Ranked matches state
  const [matches, setMatches] = useState<MatchItem[]>([]);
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
        const h = await api<{ startups: number; founders: number }>("/api/health");
        setDbStats(`${h.startups} startups · ${h.founders} founders`);
      } catch {
        setDbStats("Backend offline");
      }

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
      }
    })();
  }, []);

  async function loadTracker() {
    const items = await api<OutreachItem[]>("/api/outreach");
    setOutreachItems(items);
  }

  async function handlePdfUpload() {
    if (!cvFile) {
      setUploadStatus("Please choose a PDF file first.");
      return;
    }
    const fd = new FormData();
    fd.append("file", cvFile);
    setUploadStatus("Extracting PDF...");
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
      setUploadStatus(`Parsed via ${parsed.parser_used}. Review and save below.`);
    } catch (err) {
      setUploadStatus(`Error: ${(err as Error).message}`);
    }
  }

  async function handleSaveAndRank(e: React.FormEvent) {
    e.preventDefault();
    setSavingProfile(true);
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

  async function handleSend(dryRun: boolean) {
    if (!outreachId) return;
    await api(`/api/outreach/${outreachId}`, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ subject, body }),
    });
    try {
      const res = await api<{ delivered_to: string }>(`/api/outreach/${outreachId}/send`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ dry_run: dryRun }),
      });
      setEditorNotice(`Marked as SENT (delivered to: ${res.delivered_to}).`);
      await loadTracker();
      setView("tracker");
    } catch (err) {
      setEditorNotice(`Send failed: ${(err as Error).message}`);
    }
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
    <div className="min-h-screen bg-[#090b10] text-slate-100">
      {/* Top Navbar */}
      <header className="sticky top-0 z-20 border-b border-slate-800 bg-[#10131c]/95 backdrop-blur">
        <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-3 px-5 py-3">
          <div className="flex items-center gap-2.5">
            <span className="h-2.5 w-2.5 rounded-full bg-indigo-500" />
            <span className="text-base font-bold tracking-tight">Proof</span>
            <span className="hidden text-xs text-slate-400 sm:inline">
              Indian Startup Founder Outreach
            </span>
          </div>

          <nav className="flex flex-wrap gap-1.5">
            {(
              [
                ["onboarding", "1. Onboarding"],
                ["ranked", "2. Ranked Matches"],
                ["founder", "3. Founder Profile"],
                ["editor", "4. Email Editor"],
                ["tracker", "5. Tracker"],
              ] as [ViewKey, string][]
            ).map(([key, label]) => (
              <button
                key={key}
                onClick={() => {
                  setView(key);
                  if (key === "tracker") loadTracker();
                }}
                className={`rounded-lg px-3 py-1.5 text-sm font-medium transition ${
                  view === key
                    ? "bg-indigo-600 text-white"
                    : "text-slate-400 hover:bg-slate-800 hover:text-slate-200"
                }`}
              >
                {label}
              </button>
            ))}
          </nav>

          <span className="rounded-full border border-slate-700 bg-slate-800/80 px-3 py-1 text-xs text-slate-300">
            {dbStats}
          </span>
        </div>
      </header>

      <main className="mx-auto max-w-6xl px-5 py-6">
        {/* Screen 1: Onboarding */}
        {view === "onboarding" && (
          <section className="rounded-xl border border-slate-800 bg-[#121622] p-6">
            <h1 className="text-xl font-semibold">Step 1: Your Profile (CV Upload or Form)</h1>
            <p className="mt-1 text-sm text-slate-400">
              Upload a PDF resume to auto-extract fields via pdfplumber + local LLM/heuristic, then
              review and edit before ranking founders.
            </p>

            <div className="mt-4 flex flex-wrap items-center gap-3 rounded-lg border border-slate-800 bg-[#181d2c] p-3.5">
              <input
                type="file"
                accept=".pdf"
                onChange={(e) => setCvFile(e.target.files?.[0] || null)}
                className="text-sm text-slate-300 file:mr-3 file:rounded-md file:border-0 file:bg-slate-700 file:px-3 file:py-1.5 file:text-xs file:font-medium file:text-slate-100 hover:file:bg-slate-600"
              />
              <button
                type="button"
                onClick={handlePdfUpload}
                className="inline-flex items-center gap-1.5 rounded-lg border border-slate-700 bg-slate-800 px-3.5 py-1.5 text-sm font-medium hover:bg-slate-700"
              >
                <FileUp className="h-4 w-4" /> Extract PDF
              </button>
              {uploadStatus && <span className="text-xs text-indigo-300">{uploadStatus}</span>}
            </div>

            <form onSubmit={handleSaveAndRank} className="mt-5 grid grid-cols-1 gap-4 md:grid-cols-2">
              <label className="flex flex-col gap-1.5 text-sm text-slate-300">
                Education (comma-separated)
                <input
                  type="text"
                  value={education}
                  onChange={(e) => setEducation(e.target.value)}
                  placeholder="IIT Bombay, Stanford"
                  className="rounded-lg border border-slate-700 bg-[#0b0e16] px-3 py-2 text-sm text-slate-100 focus:border-indigo-500 focus:outline-none"
                />
              </label>

              <label className="flex flex-col gap-1.5 text-sm text-slate-300">
                Past Companies (comma-separated)
                <input
                  type="text"
                  value={companies}
                  onChange={(e) => setCompanies(e.target.value)}
                  placeholder="Flipkart, Microsoft"
                  className="rounded-lg border border-slate-700 bg-[#0b0e16] px-3 py-2 text-sm text-slate-100 focus:border-indigo-500 focus:outline-none"
                />
              </label>

              <label className="flex flex-col gap-1.5 text-sm text-slate-300">
                Skills (comma-separated)
                <input
                  type="text"
                  value={skills}
                  onChange={(e) => setSkills(e.target.value)}
                  placeholder="Python, LLMs, Distributed Systems"
                  className="rounded-lg border border-slate-700 bg-[#0b0e16] px-3 py-2 text-sm text-slate-100 focus:border-indigo-500 focus:outline-none"
                />
              </label>

              <label className="flex flex-col gap-1.5 text-sm text-slate-300">
                Target Sectors / Interests (comma-separated)
                <input
                  type="text"
                  value={interests}
                  onChange={(e) => setInterests(e.target.value)}
                  placeholder="AI/DevTools, Fintech, SaaS"
                  className="rounded-lg border border-slate-700 bg-[#0b0e16] px-3 py-2 text-sm text-slate-100 focus:border-indigo-500 focus:outline-none"
                />
              </label>

              <label className="flex flex-col gap-1.5 text-sm text-slate-300 md:col-span-2">
                Raw CV / Bio Summary
                <textarea
                  rows={5}
                  value={rawCvText}
                  onChange={(e) => setRawCvText(e.target.value)}
                  placeholder="Paste or edit your CV summary..."
                  className="rounded-lg border border-slate-700 bg-[#0b0e16] px-3 py-2 text-sm text-slate-100 focus:border-indigo-500 focus:outline-none"
                />
              </label>

              <div className="md:col-span-2">
                <button
                  type="submit"
                  disabled={savingProfile}
                  className="inline-flex items-center gap-2 rounded-lg bg-indigo-600 px-5 py-2.5 text-sm font-medium text-white hover:bg-indigo-500 disabled:opacity-60"
                >
                  <Sparkles className="h-4 w-4" />
                  {savingProfile ? "Ranking..." : "Save Profile & Rank Founders"}
                </button>
              </div>
            </form>
          </section>
        )}

        {/* Screen 2: Ranked Matches */}
        {view === "ranked" && (
          <section className="space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <h1 className="text-xl font-semibold">Step 2: Top Ranked Founder Matches</h1>
                <p className="text-sm text-slate-400">
                  Showing {filteredMatches.length} of {matches.length} ranked matches
                </p>
              </div>

              <div className="flex flex-wrap items-center gap-3">
                <label className="inline-flex cursor-pointer items-center gap-2 rounded-lg border border-slate-700 bg-[#121622] px-3 py-1.5 text-sm">
                  <input
                    type="checkbox"
                    checked={confirmedOnly}
                    onChange={(e) => setConfirmedOnly(e.target.checked)}
                    className="accent-indigo-500"
                  />
                  Confirmed emails only
                </label>

                <select
                  value={sectorFilter}
                  onChange={(e) => setSectorFilter(e.target.value)}
                  className="rounded-lg border border-slate-700 bg-[#121622] px-3 py-1.5 text-sm text-slate-200"
                >
                  {sectors.map((s) => (
                    <option key={s} value={s}>
                      {s === "ALL" ? "All Sectors" : s}
                    </option>
                  ))}
                </select>

                <button
                  onClick={async () => {
                    const ranked = await api<MatchItem[]>("/api/matches/rank?top_k=25", {
                      method: "POST",
                    });
                    setMatches(ranked);
                  }}
                  className="inline-flex items-center gap-1.5 rounded-lg border border-slate-700 bg-slate-800 px-3 py-1.5 text-sm hover:bg-slate-700"
                >
                  <RefreshCw className="h-3.5 w-3.5" /> Re-run Ranking
                </button>
              </div>
            </div>

            {filteredMatches.length === 0 ? (
              <div className="rounded-xl border border-slate-800 bg-[#121622] p-6 text-sm text-slate-400">
                No matches match the current filter. Save your profile in Onboarding or relax filters.
              </div>
            ) : (
              <div className="grid gap-3">
                {filteredMatches.map((m, idx) => {
                  const f = m.founder;
                  return (
                    <div
                      key={f.id}
                      className="flex flex-wrap items-start justify-between gap-4 rounded-xl border border-slate-800 bg-[#121622] p-4"
                    >
                      <div className="max-w-2xl space-y-1.5">
                        <div className="flex flex-wrap items-center gap-2">
                          <span className="text-base font-semibold">
                            #{idx + 1} {f.name}
                          </span>
                          <span className="text-sm text-slate-400">
                            {f.role} at <strong className="text-slate-200">{f.startup_name}</strong>
                          </span>
                        </div>
                        <div className="text-xs text-slate-400">
                          {f.sector} · {f.stage} · {f.city} · College: {f.college}
                        </div>
                        <div className="flex flex-wrap gap-1.5 pt-1">
                          {m.reasons.map((r, i) => (
                            <span
                              key={i}
                              className="rounded-full border border-indigo-500/35 bg-indigo-500/15 px-2.5 py-0.5 text-xs text-indigo-200"
                            >
                              {r}
                            </span>
                          ))}
                        </div>
                      </div>

                      <div className="flex flex-col items-end gap-2.5">
                        <div className="flex items-center gap-2">
                          <span className="rounded-full border border-slate-700 bg-slate-800 px-2.5 py-0.5 text-xs font-medium">
                            Score: {m.score}
                          </span>
                          <span
                            className={`rounded-full border px-2.5 py-0.5 text-xs font-medium ${STATUS_BADGE[f.email_status]}`}
                          >
                            {f.email_status}
                          </span>
                        </div>
                        <div className="flex gap-2">
                          <button
                            onClick={() => handleOpenFounder(f.id)}
                            className="rounded-lg border border-slate-700 bg-slate-800 px-3 py-1.5 text-xs font-medium hover:bg-slate-700"
                          >
                            View Profile
                          </button>
                          <button
                            onClick={() => handleDraftEmail(f)}
                            className="inline-flex items-center gap-1 rounded-lg bg-indigo-600 px-3 py-1.5 text-xs font-medium text-white hover:bg-indigo-500"
                          >
                            <Mail className="h-3.5 w-3.5" /> Draft Email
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

        {/* Screen 3: Founder Profile */}
        {view === "founder" && (
          <section className="rounded-xl border border-slate-800 bg-[#121622] p-6">
            {!selectedFounder ? (
              <p className="text-sm text-slate-400">
                Select a founder from Ranked Matches to view their full profile.
              </p>
            ) : (
              <div className="space-y-4">
                <div className="flex flex-wrap items-start justify-between gap-4">
                  <div>
                    <h1 className="text-xl font-semibold">{selectedFounder.name}</h1>
                    <p className="text-sm text-slate-400">
                      {selectedFounder.role} at{" "}
                      <strong className="text-slate-200">{selectedFounder.startup_name}</strong> (
                      {selectedFounder.stage} · {selectedFounder.sector} · {selectedFounder.city})
                    </p>
                  </div>
                  <button
                    onClick={() => handleDraftEmail(selectedFounder)}
                    className="inline-flex items-center gap-1.5 rounded-lg bg-indigo-600 px-4 py-2 text-sm font-medium text-white hover:bg-indigo-500"
                  >
                    <Mail className="h-4 w-4" /> Draft Outreach Email
                  </button>
                </div>

                <div className="grid gap-3 rounded-lg border border-slate-800 bg-[#181d2c] p-4 text-sm">
                  <p>
                    <strong className="text-slate-300">Bio:</strong> {selectedFounder.bio}
                  </p>
                  <p>
                    <strong className="text-slate-300">College:</strong> {selectedFounder.college}{" "}
                    &nbsp;|&nbsp; <strong className="text-slate-300">Past Companies:</strong>{" "}
                    {selectedFounder.past_companies?.join(", ") || "None listed"}
                  </p>
                  <p>
                    <strong className="text-slate-300">Skills:</strong> {selectedFounder.skills}
                  </p>
                  <p className="flex flex-wrap items-center gap-2">
                    <strong className="text-slate-300">Email:</strong>{" "}
                    <span>{selectedFounder.email || "N/A"}</span>
                    <span
                      className={`rounded-full border px-2 py-0.5 text-xs ${STATUS_BADGE[selectedFounder.email_status]}`}
                    >
                      {selectedFounder.email_status}
                    </span>
                    <span className="text-xs text-slate-400">
                      ({selectedFounder.email_source || "n/a"})
                    </span>
                  </p>
                </div>

                <div className="space-y-2 pt-2">
                  <h2 className="text-base font-semibold">About {selectedFounder.startup_name}</h2>
                  <p className="text-sm text-slate-300">{selectedFounder.description}</p>
                  <p className="text-sm text-slate-300">
                    <strong>Why work here:</strong> {selectedFounder.why_work_here}
                  </p>
                  <div className="flex gap-4 pt-1 text-xs">
                    <a
                      href={selectedFounder.source_url}
                      target="_blank"
                      rel="noreferrer"
                      className="inline-flex items-center gap-1 text-indigo-400 hover:underline"
                    >
                      Founder source <ExternalLink className="h-3 w-3" />
                    </a>
                    {selectedFounder.startup_source_url && (
                      <a
                        href={selectedFounder.startup_source_url}
                        target="_blank"
                        rel="noreferrer"
                        className="inline-flex items-center gap-1 text-indigo-400 hover:underline"
                      >
                        Startup source <ExternalLink className="h-3 w-3" />
                      </a>
                    )}
                  </div>
                </div>
              </div>
            )}
          </section>
        )}

        {/* Screen 4: Email Editor */}
        {view === "editor" && (
          <section className="rounded-xl border border-slate-800 bg-[#121622] p-6 space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <h1 className="text-xl font-semibold">Step 4: Fact-Checked Email Editor</h1>
              <span className="rounded-full border border-slate-700 bg-slate-800 px-3 py-1 text-xs">
                {wordCount} words
              </span>
            </div>

            <div className="rounded-lg border border-indigo-500/35 bg-indigo-500/10 p-3 text-xs text-indigo-200">
              <strong>Safety Rule:</strong> Sending delivers <strong>ONLY</strong> to your own
              configured <code>USER_SELF_EMAIL</code> via Gmail SMTP—never to real founders.
            </div>

            {editorFounder && editorFounder.email_status !== "confirmed" && (
              <div className="flex items-center gap-2 rounded-lg border border-amber-500/40 bg-amber-500/10 p-3 text-xs text-amber-200">
                <AlertTriangle className="h-4 w-4 shrink-0" />
                <span>
                  This founder&apos;s email (<code>{editorFounder.email}</code>) is{" "}
                  <strong>{editorFounder.email_status}</strong> ({editorFounder.email_source}).
                  Verify before real-world outreach.
                </span>
              </div>
            )}

            <div className="text-xs text-slate-400">
              {outreachId
                ? `Outreach #${outreachId} · Founder: ${editorFounder?.name} (${editorFounder?.startup_name}) · Generator: ${editorGenerator}`
                : "No draft selected. Choose a founder from Ranked Matches."}
            </div>

            <div className="space-y-3">
              <label className="flex flex-col gap-1.5 text-sm text-slate-300">
                Subject
                <input
                  type="text"
                  value={subject}
                  onChange={(e) => setSubject(e.target.value)}
                  className="rounded-lg border border-slate-700 bg-[#0b0e16] px-3 py-2 text-sm text-slate-100 focus:border-indigo-500 focus:outline-none"
                />
              </label>

              <label className="flex flex-col gap-1.5 text-sm text-slate-300">
                Body (~100 words, grounded in stored facts)
                <textarea
                  rows={9}
                  value={body}
                  onChange={(e) => setBody(e.target.value)}
                  className="rounded-lg border border-slate-700 bg-[#0b0e16] px-3 py-2 text-sm text-slate-100 focus:border-indigo-500 focus:outline-none"
                />
              </label>
            </div>

            {validationState.checked && (
              <div
                className={`flex items-center gap-2 rounded-lg border p-3 text-xs ${
                  validationState.valid
                    ? "border-emerald-500/40 bg-emerald-500/10 text-emerald-200"
                    : "border-rose-500/40 bg-rose-500/10 text-rose-200"
                }`}
              >
                {validationState.valid ? (
                  <>
                    <CheckCircle2 className="h-4 w-4 shrink-0" />
                    <span>
                      Fact-check passed: all mentioned companies and colleges exist in stored facts.
                    </span>
                  </>
                ) : (
                  <>
                    <AlertTriangle className="h-4 w-4 shrink-0" />
                    <span>Fact-check failed: {validationState.violations.join(" | ")}</span>
                  </>
                )}
              </div>
            )}

            {editorNotice && (
              <div className="rounded-lg border border-slate-700 bg-slate-800/80 p-3 text-xs text-slate-200">
                {editorNotice}
              </div>
            )}

            <div className="flex flex-wrap gap-2.5">
              <button
                onClick={handleValidate}
                className="inline-flex items-center gap-1.5 rounded-lg border border-slate-700 bg-slate-800 px-3.5 py-2 text-sm hover:bg-slate-700"
              >
                <ShieldCheck className="h-4 w-4" /> Validate Facts
              </button>
              <button
                onClick={handleSaveDraft}
                className="rounded-lg border border-slate-700 bg-slate-800 px-3.5 py-2 text-sm hover:bg-slate-700"
              >
                Save Draft
              </button>
              <button
                onClick={() => handleSend(false)}
                className="inline-flex items-center gap-1.5 rounded-lg bg-indigo-600 px-4 py-2 text-sm font-medium text-white hover:bg-indigo-500"
              >
                <Send className="h-4 w-4" /> Send Test to My Email
              </button>
              <button
                onClick={() => handleSend(true)}
                className="inline-flex items-center gap-1.5 rounded-lg border border-slate-700 px-3.5 py-2 text-sm text-slate-300 hover:bg-slate-800"
              >
                <UserCheck className="h-4 w-4" /> Simulate Send (Dry Run)
              </button>
            </div>
          </section>
        )}

        {/* Screen 5: Outreach Tracker */}
        {view === "tracker" && (
          <section className="space-y-4">
            <div className="flex items-center justify-between">
              <h1 className="text-xl font-semibold">Step 5: Outreach Tracker</h1>
              <button
                onClick={loadTracker}
                className="inline-flex items-center gap-1.5 rounded-lg border border-slate-700 bg-slate-800 px-3 py-1.5 text-sm hover:bg-slate-700"
              >
                <RefreshCw className="h-3.5 w-3.5" /> Refresh
              </button>
            </div>

            <div className="grid grid-cols-1 gap-3 md:grid-cols-2 lg:grid-cols-4">
              {OUTREACH_STATUSES.map((st) => {
                const colItems = outreachItems.filter((i) => i.status === st);
                return (
                  <div
                    key={st}
                    className="min-h-[260px] rounded-xl border border-slate-800 bg-[#121622] p-3.5"
                  >
                    <h2 className="mb-3 text-xs font-semibold uppercase tracking-wider text-slate-400">
                      {st} ({colItems.length})
                    </h2>
                    <div className="space-y-2.5">
                      {colItems.length === 0 ? (
                        <p className="text-xs text-slate-500">None</p>
                      ) : (
                        colItems.map((item) => (
                          <div
                            key={item.id}
                            className="space-y-2 rounded-lg border border-slate-700/80 bg-[#181d2c] p-3 text-xs"
                          >
                            <div className="font-semibold text-slate-200">
                              {item.founder_name}{" "}
                              <span className="font-normal text-slate-400">
                                ({item.startup_name})
                              </span>
                            </div>
                            <div className="text-slate-400">{item.subject}</div>
                            <select
                              value={item.status}
                              onChange={(e) =>
                                handleUpdateOutreach(item.id, e.target.value as OutreachStatus)
                              }
                              className="w-full rounded border border-slate-700 bg-[#0b0e16] px-2 py-1 text-xs text-slate-200"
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
                              placeholder="Add notes..."
                              onBlur={(e) =>
                                handleUpdateOutreach(item.id, undefined, e.target.value)
                              }
                              className="w-full rounded border border-slate-700 bg-[#0b0e16] px-2 py-1 text-xs text-slate-200"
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
