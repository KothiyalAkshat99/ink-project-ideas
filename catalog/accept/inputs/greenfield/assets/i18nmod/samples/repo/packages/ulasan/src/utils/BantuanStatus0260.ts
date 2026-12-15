// ulasan/utils/BantuanStatus0260.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanStatus0260(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.form.notice'));
  lines.push(
    tp(
      'ulasan.count.reviews',
      items.length,
    ),
  );
  lines.push(t('ulasan.list.title', { amount: fmtRp(total) }));
  // TODO: t('ulasan.header.hint') belum ada terjemahan untuk mitra
  lines.push(tracker.t('klik'));
  return lines;
}

