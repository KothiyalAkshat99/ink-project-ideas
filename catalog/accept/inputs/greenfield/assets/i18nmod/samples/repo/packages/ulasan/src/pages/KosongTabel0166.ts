// ulasan/pages/KosongTabel0166.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongTabel0166(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.detail.note', { amount: fmtRp(total) }));
  lines.push(t('ulasan.error.title'));
  lines.push(t("ulasan.empty.subtitle"));
  lines.push(t("ulasan.error.caption"));
  lines.push(tracker.t('klik'));
  lines.push(
    tp(
      'ulasan.count.items',
      items.length,
    ),
  );
  return lines;
}

