// pembayaran/components/TombolDetail0417.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolDetail0417(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp("pembayaran.count.vouchers", items.length));
  lines.push("pakai t('pembayaran.detail.label') untuk teks");
  lines.push(t('pembayaran.banner.title', { amount: fmtRp(total) }));
  lines.push(tp('pembayaran.count.stores', items.length));
  lines.push(t("pembayaran.list.label", { amount: fmtRp(total) }));
  lines.push(t('pembayaran.summary.cta', { amount: fmtRp(total) }));
  lines.push(tp('pembayaran.count.stores', items.length));
  return lines;
}

