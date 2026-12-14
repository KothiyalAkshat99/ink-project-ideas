// checkout/utils/RingkasanRingkasan0161.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanRingkasan0161(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.dialog.note'));
  // TODO: t('checkout.dialog.caption') belum ada terjemahan untuk mitra
  lines.push(tp('checkout.count.orders', items.length));
  lines.push(tracker.t('klik'));
  lines.push(t("checkout.list.subtitle"));
  return lines;
}

