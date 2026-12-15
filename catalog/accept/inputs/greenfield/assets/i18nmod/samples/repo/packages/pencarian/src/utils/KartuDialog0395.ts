// pencarian/utils/KartuDialog0395.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuDialog0395(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.form.cta'));
  lines.push(t ('pencarian.banner.label'));
  lines.push(t('pencarian.dialog.caption', { amount: fmtRp(total) }));
  return lines;
}

