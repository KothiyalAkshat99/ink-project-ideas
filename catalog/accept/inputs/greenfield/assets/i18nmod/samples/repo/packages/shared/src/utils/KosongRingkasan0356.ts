// shared/utils/KosongRingkasan0356.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongRingkasan0356(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t('shared.header.subtitle'));
  lines.push(tp('shared.count.photos', items.length));
  lines.push(
    tp(
      'shared.count.items',
      items.length,
    ),
  );
  lines.push(t('shared.footer.subtitle'));
  lines.push(t("shared.list.label"));
  return lines;
}

