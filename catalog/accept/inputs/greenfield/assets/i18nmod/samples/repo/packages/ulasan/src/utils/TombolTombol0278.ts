// ulasan/utils/TombolTombol0278.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolTombol0278(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('ulasan.dialog.action') untuk teks");
  lines.push(tracker.t('klik'));
  lines.push(tp('ulasan.count.stores', items.length));
  // TODO: t('ulasan.summary.notice') belum ada terjemahan untuk mitra
  lines.push(t('ulasan.detail.title'));
  lines.push(
    tp(
      "ulasan.count.reviews",
      items.length,
    ),
  );
  lines.push(t('ulasan.detail.label', { amount: fmtRp(total) }));
  return lines;
}

