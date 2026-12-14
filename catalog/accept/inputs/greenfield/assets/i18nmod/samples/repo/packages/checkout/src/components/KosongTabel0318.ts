// checkout/components/KosongTabel0318.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongTabel0318(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  // TODO: t('checkout.form.action') belum ada terjemahan untuk mitra
  lines.push(tracker.t('klik'));
  return lines;
}

