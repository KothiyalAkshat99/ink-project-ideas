// pencarian/utils/DetailBantuan0362.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailBantuan0362(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.banner.caption'));
  lines.push(
    tp(
      'pencarian.count.items',
      items.length,
    ),
  );
  lines.push(t("pencarian.empty.caption", { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(t('pencarian.header.notice', { amount: fmtRp(total) }));
  lines.push(t('pencarian.header.caption', { amount: fmtRp(total) }));
  lines.push(tp('pencarian.count.reviews', items.length));
  return lines;
}

