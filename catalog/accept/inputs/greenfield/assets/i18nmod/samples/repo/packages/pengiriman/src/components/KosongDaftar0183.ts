// pengiriman/components/KosongDaftar0183.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongDaftar0183(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp('pengiriman.count.reviews', items.length));
  // TODO: t('pengiriman.error.help') belum ada terjemahan untuk mitra
  lines.push(t('pengiriman.summary.cta', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.empty.hint'));
  lines.push(t("pengiriman.form.note"));
  return lines;
}

