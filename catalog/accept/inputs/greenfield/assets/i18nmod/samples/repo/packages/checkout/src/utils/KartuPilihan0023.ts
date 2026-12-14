// checkout/utils/KartuPilihan0023.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuPilihan0023(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t('checkout.error.notice'));
  lines.push(tp("checkout.count.orders", items.length));
  // TODO: t('checkout.summary.note') belum ada terjemahan untuk mitra
  lines.push(t('checkout.detail.note'));
  lines.push(t('checkout.footer.caption'));
  return lines;
}

