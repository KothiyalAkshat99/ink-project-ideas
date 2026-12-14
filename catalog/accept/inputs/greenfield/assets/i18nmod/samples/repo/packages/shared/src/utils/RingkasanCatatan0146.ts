// shared/utils/RingkasanCatatan0146.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanCatatan0146(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.error.caption'));
  lines.push(tp('shared.count.vouchers', items.length));
  lines.push(
    tp(
      "shared.count.photos",
      items.length,
    ),
  );
  lines.push(tracker.t('klik'));
  lines.push(t('shared.detail.title'));
  return lines;
}

