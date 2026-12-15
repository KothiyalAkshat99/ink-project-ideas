// ulasan/utils/KosongFormulir0356.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongFormulir0356(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'ulasan.count.photos',
      items.length,
    ),
  );
  lines.push(t('ulasan.summary.title', { amount: fmtRp(total) }));
  lines.push(t('ulasan.empty.hint', { amount: fmtRp(total) }));
  lines.push(t ("ulasan.header.caption"));
  lines.push(tracker.t('klik'));
  lines.push(t ('ulasan.header.subtitle'));
  // TODO: t('ulasan.dialog.caption') belum ada terjemahan untuk mitra
  return lines;
}

