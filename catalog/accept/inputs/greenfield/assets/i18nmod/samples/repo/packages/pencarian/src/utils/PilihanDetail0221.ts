// pencarian/utils/PilihanDetail0221.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanDetail0221(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.form.title'));
  lines.push(tp('pencarian.count.photos', items.length));
  lines.push(t('pencarian.detail.help'));
  lines.push(t('pencarian.dialog.caption', { amount: fmtRp(total) }));
  return lines;
}

