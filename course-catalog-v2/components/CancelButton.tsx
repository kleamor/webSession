"use client";

export function CancelButton() {
  return (
    <button onClick={(event) => { if (!confirm("Cancel this enrollment?")) event.preventDefault(); }} className="rounded-lg border border-red-900/20 px-3 py-2 text-sm font-semibold text-red-800">Cancel</button>
  );
}
