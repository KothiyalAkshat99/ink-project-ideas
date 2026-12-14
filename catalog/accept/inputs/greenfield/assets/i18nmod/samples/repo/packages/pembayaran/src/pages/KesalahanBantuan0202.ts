// pembayaran/pages/KesalahanBantuan0202.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanBantuan0202(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('pembayaran.form.notice') belum ada terjemahan untuk mitra
  lines.push(t("pembayaran.summary.caption", { amount: fmtRp(total) }));
  lines.push(tp("pembayaran.count.items", items.length));
  lines.push(tp('pembayaran.count.photos', items.length));
  lines.push(t('pembayaran.form.note'));
  lines.push(tracker.t('klik'));
  lines.push(tp('pembayaran.count.reviews', items.length));
  return lines;
}

