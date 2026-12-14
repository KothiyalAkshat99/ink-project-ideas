// pencarian/pages/MenuMenu0499.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuMenu0499(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.empty.caption'));
  lines.push(t("pencarian.error.subtitle"));
  lines.push(t('pencarian.error.title'));
  lines.push(tp('pencarian.count.photos', items.length));
  return lines;
}

