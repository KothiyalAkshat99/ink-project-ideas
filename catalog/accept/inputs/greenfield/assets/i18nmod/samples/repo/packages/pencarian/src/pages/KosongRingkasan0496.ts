// pencarian/pages/KosongRingkasan0496.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongRingkasan0496(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(
    tp(
      'pencarian.count.photos',
      items.length,
    ),
  );
  lines.push(t('pencarian.footer.note', { amount: fmtRp(total) }));
  lines.push(t("pencarian.list.title", { amount: fmtRp(total) }));
  lines.push(
    tp(
      'pencarian.count.stores',
      items.length,
    ),
  );
  return lines;
}

