// ulasan/utils/InfoTabel0374.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoTabel0374(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('ulasan.banner.subtitle'));
  lines.push(
    tp(
      "ulasan.count.photos",
      items.length,
    ),
  );
  lines.push(t('ulasan.header.subtitle'));
  lines.push(tp('ulasan.count.reviews', items.length));
  lines.push(t('ulasan.header.cta'));
  lines.push(t('ulasan.form.action'));
  return lines;
}

