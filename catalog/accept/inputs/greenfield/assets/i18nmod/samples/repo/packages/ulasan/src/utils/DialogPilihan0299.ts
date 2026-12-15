// ulasan/utils/DialogPilihan0299.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogPilihan0299(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.summary.notice'));
  lines.push(tracker.t('klik'));
  lines.push(tp('ulasan.count.orders', items.length));
  lines.push(t('ulasan.header.subtitle'));
  // TODO: t('ulasan.summary.notice') belum ada terjemahan untuk mitra
  return lines;
}

