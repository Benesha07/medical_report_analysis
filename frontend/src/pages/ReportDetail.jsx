import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { Download, MessageCircle, Volume2, VolumeX, Trash2, Loader2 } from "lucide-react";
import api from "../lib/api";
import { downloadFile, formatDate, parseRange } from "../lib/utils";
import { useToast } from "../context/ToastContext";
import { useLanguage } from "../context/LanguageContext";
import PageHeader from "../components/PageHeader";
import Card from "../components/Card";
import RangeBar from "../components/RangeBar";
import StatusBadge from "../components/StatusBadge";
import Disclaimer from "../components/Disclaimer";

const SPEECH_LANG = { en: "en-IN", ta: "ta-IN", hi: "hi-IN" };

export default function ReportDetail() {
  const { id } = useParams();
  const { t, lang } = useLanguage();
  const toast = useToast();
  const navigate = useNavigate();
  const [report, setReport] = useState(null);
  const [speaking, setSpeaking] = useState(false);

  useEffect(() => {
    api.get(`/reports/${id}/`).then((r) => setReport(r.data)).catch(() => toast.error("Could not load this report."));
    return () => window.speechSynthesis?.cancel();
  }, [id]);

  function toggleSpeech() {
    if (!window.speechSynthesis) return toast.error("Your browser doesn't support text-to-speech.");
    if (speaking) {
      window.speechSynthesis.cancel();
      return setSpeaking(false);
    }
    const text = `${report.summary.overall_summary_text}. ${report.summary.recommendation}`;
    const utter = new SpeechSynthesisUtterance(text);
    utter.lang = SPEECH_LANG[lang] || "en-IN";
    utter.onend = () => setSpeaking(false);
    window.speechSynthesis.speak(utter);
    setSpeaking(true);
  }

  async function remove() {
    if (!window.confirm("Delete this report and its summary? This can't be undone.")) return;
    await api.delete(`/reports/${id}/`);
    toast.success("Report deleted.");
    navigate("/reports");
  }

  const dl = (path, name) => downloadFile(path, name).catch(() => toast.error("Download failed."));

  if (!report) return <div className="p-8"><Loader2 className="animate-spin text-[var(--color-primary)]" /></div>;

  const btn = "inline-flex items-center gap-2 rounded-xl border border-[var(--color-border)] bg-[var(--color-card)] px-3.5 py-2 text-xs font-medium hover:border-[var(--color-primary)]";

  return (
    <div className="mx-auto max-w-4xl p-6 md:p-8">
      <PageHeader
        title={report.report_name || report.original_filename}
        subtitle={`${report.hospital_name || "No hospital"} · ${formatDate(report.report_date || report.uploaded_at)}`}
        action={<button onClick={remove} className="text-[var(--color-muted)] hover:text-[var(--color-status-low)]" title="Delete report"><Trash2 size={18} /></button>}
      />

      {report.status === "failed" && (
        <Card className="mb-5 border-[var(--color-status-low)]">
          <p className="text-sm font-medium">We couldn't read this report.</p>
          <p className="mt-1 text-xs text-[var(--color-muted)]">{report.error_message || "Try uploading a clearer scan or a text-based PDF."}</p>
        </Card>
      )}

      {report.summary && (
        <Card className="mb-5">
          <div className="mb-3 flex items-center justify-between">
            <h2 className="text-base font-semibold">{t("overallSummary")}</h2>
            <button onClick={toggleSpeech} className={btn}>
              {speaking ? <VolumeX size={14} /> : <Volume2 size={14} />} {speaking ? "Stop" : "Read aloud"}
            </button>
          </div>
          <p className="whitespace-pre-line text-sm leading-relaxed">{report.summary.overall_summary_text}</p>
          <p className="mt-4 text-sm"><span className="font-semibold">{t("recommendation")}:</span> {report.summary.recommendation}</p>
        </Card>
      )}

      {report.extracted_tests.length > 0 && (
        <div className="mb-5 grid gap-3">
          {report.extracted_tests.map((test) => {
            const { low, high } = parseRange(test.reference_range);
            return (
              <Card key={test.id}>
                <div className="flex flex-wrap items-start justify-between gap-3">
                  <div>
                    <h3 className="text-sm font-semibold">{test.test_name}</h3>
                    <p className="mt-1 font-mono text-xl font-semibold">
                      {test.value} <span className="text-xs font-medium text-[var(--color-muted)]">{test.unit}</span>
                    </p>
                  </div>
                  <StatusBadge status={test.range_status} />
                </div>
                <div className="mt-3">
                  <RangeBar value={test.numeric_value} low={low} high={high} unit={test.unit} status={test.range_status} />
                </div>
                <p className="mt-3 text-sm leading-relaxed text-[var(--color-muted)]">{test.ai_explanation}</p>
              </Card>
            );
          })}
        </div>
      )}

      <div className="mb-5 flex flex-wrap gap-2">
        <button className={btn} onClick={() => dl(`/reports/${id}/download/summary-pdf/`, `summary_${id}.pdf`)}><Download size={14} />{t("downloadSummaryPdf")}</button>
        <button className={btn} onClick={() => dl(`/reports/${id}/download/full-pdf/`, `full_report_${id}.pdf`)}><Download size={14} />{t("downloadFullPdf")}</button>
        <button className={btn} onClick={() => dl(`/reports/${id}/download/summary-text/`, `summary_${id}.txt`)}><Download size={14} />{t("downloadText")}</button>
        <Link className={btn} to={`/chat?report=${id}`}><MessageCircle size={14} />{t("askAboutReport")}</Link>
      </div>

      <Disclaimer />
    </div>
  );
}
