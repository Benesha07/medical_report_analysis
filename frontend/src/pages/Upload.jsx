import { useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import { UploadCloud, FileText, Loader2 } from "lucide-react";
import api from "../lib/api";
import { useToast } from "../context/ToastContext";
import { useLanguage } from "../context/LanguageContext";
import PageHeader from "../components/PageHeader";
import Card from "../components/Card";
import { inputCls } from "../components/AuthShell";

const ALLOWED = [".pdf", ".jpg", ".jpeg", ".png", ".txt"];
const MAX_MB = 15;

export default function Upload() {
  const toast = useToast();
  const { t } = useLanguage();
  const navigate = useNavigate();
  const inputRef = useRef(null);
  const [file, setFile] = useState(null);
  const [meta, setMeta] = useState({ report_name: "", hospital_name: "", report_date: "" });
  const [dragging, setDragging] = useState(false);
  const [progress, setProgress] = useState(0);
  const [phase, setPhase] = useState("idle"); // idle | uploading | analysing

  function pick(f) {
    if (!f) return;
    const ext = "." + f.name.split(".").pop().toLowerCase();
    if (!ALLOWED.includes(ext)) return toast.error(`${ext} files aren't supported. Use PDF, JPG, PNG or TXT.`);
    if (f.size > MAX_MB * 1024 * 1024) return toast.error(`That file is over ${MAX_MB}MB.`);
    setFile(f);
    if (!meta.report_name) setMeta((m) => ({ ...m, report_name: f.name.replace(/\.[^.]+$/, "") }));
  }

  async function submit(e) {
    e.preventDefault();
    if (!file) return;
    const body = new FormData();
    body.append("file", file);
    Object.entries(meta).forEach(([k, v]) => v && body.append(k, v));
    setPhase("uploading");
    try {
      const { data } = await api.post("/reports/upload/", body, {
        onUploadProgress: (p) => {
          const pct = Math.round((p.loaded / (p.total || file.size)) * 100);
          setProgress(pct);
          if (pct >= 100) setPhase("analysing");
        },
      });
      if (data.status === "failed") toast.error("We saved the file but couldn't read it. Try a clearer scan.");
      else toast.success("Report analysed.");
      navigate(`/reports/${data.id}`);
    } catch (err) {
      const msg = err.response?.data?.file?.[0] || "Upload failed. Try again.";
      toast.error(msg);
      setPhase("idle");
      setProgress(0);
    }
  }

  const busy = phase !== "idle";

  return (
    <div className="mx-auto max-w-2xl p-6 md:p-8">
      <PageHeader title={t("upload")} subtitle="We'll read the report, flag values outside the normal range, and explain them in plain language." />
      <form onSubmit={submit} className="space-y-4">
        <div
          onClick={() => !busy && inputRef.current?.click()}
          onDragOver={(e) => { e.preventDefault(); setDragging(true); }}
          onDragLeave={() => setDragging(false)}
          onDrop={(e) => { e.preventDefault(); setDragging(false); pick(e.dataTransfer.files[0]); }}
          className={`cursor-pointer rounded-2xl border-2 border-dashed p-10 text-center transition ${
            dragging ? "border-[var(--color-primary)] bg-[var(--color-primary-light)]" : "border-[var(--color-border)] bg-[var(--color-card)]"
          }`}
        >
          <input ref={inputRef} type="file" hidden accept={ALLOWED.join(",")} onChange={(e) => pick(e.target.files[0])} />
          {file ? (
            <div className="flex items-center justify-center gap-3">
              <FileText className="text-[var(--color-primary)]" />
              <div className="text-left">
                <p className="text-sm font-medium">{file.name}</p>
                <p className="text-xs text-[var(--color-muted)]">{(file.size / 1024).toFixed(0)} KB</p>
              </div>
            </div>
          ) : (
            <>
              <UploadCloud className="mx-auto mb-3 text-[var(--color-primary)]" size={32} />
              <p className="text-sm font-medium">{t("dragDrop")}</p>
              <p className="mt-1 text-xs text-[var(--color-muted)]">{t("supportedFormats")}</p>
            </>
          )}
        </div>

        <Card className="grid gap-3 sm:grid-cols-2">
          <input className={`${inputCls} sm:col-span-2`} placeholder="Report name" value={meta.report_name} onChange={(e) => setMeta({ ...meta, report_name: e.target.value })} />
          <input className={inputCls} placeholder="Hospital or lab" value={meta.hospital_name} onChange={(e) => setMeta({ ...meta, hospital_name: e.target.value })} />
          <input className={inputCls} type="date" value={meta.report_date} onChange={(e) => setMeta({ ...meta, report_date: e.target.value })} />
        </Card>

        {busy && (
          <div>
            <div className="h-2 overflow-hidden rounded-full bg-[var(--color-border)]">
              <div className="h-full bg-[var(--color-primary)] transition-all" style={{ width: `${phase === "analysing" ? 100 : progress}%` }} />
            </div>
            <p className="mt-2 flex items-center gap-2 text-xs text-[var(--color-muted)]">
              <Loader2 size={13} className="animate-spin" />
              {phase === "uploading" ? `Uploading… ${progress}%` : "Reading the report and preparing your summary…"}
            </p>
          </div>
        )}

        <button disabled={!file || busy} className="w-full rounded-xl bg-[var(--color-primary)] px-4 py-3 text-sm font-semibold text-white hover:bg-[var(--color-primary-dark)] disabled:opacity-50">
          Analyse report
        </button>
      </form>
    </div>
  );
}
