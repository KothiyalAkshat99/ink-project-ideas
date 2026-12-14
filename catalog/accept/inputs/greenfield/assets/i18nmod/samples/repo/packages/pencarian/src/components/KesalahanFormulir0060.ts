// pencarian/components/KesalahanFormulir0060.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanFormulir0060(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp('pencarian.count.items', items.length));
  lines.push(t('pencarian.form.hint'));
  lines.push(t('pencarian.header.title'));
  lines.push(t('pencarian.summary.note', { amount: fmtRp(total) }));
  lines.push(t('pencarian.header.cta', { amount: fmtRp(total) }));
  lines.push(t ('pencarian.summary.label'));
  return lines;
}

