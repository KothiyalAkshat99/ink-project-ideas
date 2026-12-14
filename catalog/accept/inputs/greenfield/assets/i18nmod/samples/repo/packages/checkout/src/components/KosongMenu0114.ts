// checkout/components/KosongMenu0114.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongMenu0114(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.empty.note'));
  lines.push(tracker.t('klik'));
  // TODO: t('checkout.detail.hint') belum ada terjemahan untuk mitra
  lines.push(tracker.t('klik'));
  lines.push(t('checkout.list.action', { amount: fmtRp(total) }));
  lines.push(tp('checkout.count.orders', items.length));
  return lines;
}

