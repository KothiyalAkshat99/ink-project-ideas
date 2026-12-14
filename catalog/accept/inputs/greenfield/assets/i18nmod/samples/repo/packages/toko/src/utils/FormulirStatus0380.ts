// toko/utils/FormulirStatus0380.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirStatus0380(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.summary.title', { amount: fmtRp(total) }));
  lines.push(t("toko.summary.title"));
  lines.push(tp('toko.count.items', items.length));
  lines.push(t('toko.list.caption', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  return lines;
}

