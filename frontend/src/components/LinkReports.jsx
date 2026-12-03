const status = {
  "HIGH RISK": { label: "High risk", tone: "bg-red-100 text-red-800" },
  REVIEW: { label: "Review before opening", tone: "bg-amber-100 text-amber-900" },
  "LOW SIGNALS": { label: "Few warning signs", tone: "bg-slate-100 text-slate-700" },
};

export default function LinkReports({ links }) {
  if (!links?.length) return null;

  return (
    <section aria-label="Link check" className="w-full max-w-2xl rounded-2xl border border-slate-200 bg-white p-4 shadow-sm">
      <h3 className="font-bold text-slate-900">Link check</h3>
      <p className="mt-1 text-xs leading-relaxed text-slate-600">
        This check uses the URL text alone. A link can still be risky when few warning signs appear.
      </p>
      <ul className="mt-3 space-y-3">
        {links.map(({ domain, level, signals }) => {
          const { label, tone } = status[level];
          return (
            <li key={JSON.stringify([domain, signals])} className="rounded-xl border border-slate-200 p-3">
              <div className="flex flex-wrap items-center gap-2">
                <span className="min-w-0 break-all font-mono text-sm font-semibold text-slate-900">{domain || "Unreadable address"}</span>
                <span className={`rounded-full px-2 py-1 text-xs font-semibold ${tone}`}>{label}</span>
              </div>
              {signals.length ? (
                <ul className="mt-2 list-disc space-y-1 pl-5 text-sm text-slate-700">
                  {signals.map(reason => <li key={reason}>{reason}</li>)}
                </ul>
              ) : (
                <p className="mt-2 text-sm text-slate-600">No common warning signs found in the URL.</p>
              )}
            </li>
          );
        })}
      </ul>
    </section>
  );
}
