// pembayaran/utils/InfoDetail0398.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoDetail0398(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.header.caption', { amount: fmtRp(total) }));
  lines.push(tp('pembayaran.count.items', items.length));
  lines.push(tp("pembayaran.count.orders", items.length));
  lines.push(t('pembayaran.form.hint', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.header.subtitle'));
  lines.push(t("pembayaran.banner.title", { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  return lines;
}

