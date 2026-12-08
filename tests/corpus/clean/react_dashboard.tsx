import React from "react";

export function InvoiceQueue({ count }: { count: number }) {
  return (
    <section className="rounded-lg border border-slate-200 bg-white p-6 text-slate-900">
      <h2 className="text-lg font-semibold">Pending supplier invoices ({count})</h2>
      <p className="mt-2 text-sm text-slate-600">
        Export approved batches to CSV before the 16:00 bank cutoff.
      </p>
      <button
        type="button"
        className="mt-4 rounded-md bg-slate-900 px-4 py-2 text-sm font-medium text-white focus-visible:outline"
      >
        Download CSV batch
      </button>
    </section>
  );
}
