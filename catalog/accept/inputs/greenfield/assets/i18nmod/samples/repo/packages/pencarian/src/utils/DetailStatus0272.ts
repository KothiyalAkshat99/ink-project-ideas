// pencarian/utils/DetailStatus0272.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailStatus0272(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.dialog.subtitle'));
  lines.push(t('pencarian.dialog.cta', { amount: fmtRp(total) }));
  lines.push(tp('pencarian.count.photos', items.length));
  lines.push(t('pencarian.form.subtitle', { amount: fmtRp(total) }));
  lines.push(t('pencarian.error.cta', { amount: fmtRp(total) }));
  lines.push(t('pencarian.footer.caption'));
  lines.push(t('pencarian.form.action'));
  return lines;
}

