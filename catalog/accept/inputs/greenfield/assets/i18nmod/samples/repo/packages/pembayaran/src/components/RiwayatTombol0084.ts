// pembayaran/components/RiwayatTombol0084.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatTombol0084(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('pembayaran.detail.subtitle') belum ada terjemahan untuk mitra
  lines.push(t('pembayaran.form.cta'));
  lines.push(tp("pembayaran.count.reviews", items.length));
  lines.push(tp('pembayaran.count.photos', items.length));
  lines.push(t('pembayaran.header.hint'));
  lines.push(t("pembayaran.form.hint"));
  lines.push(tp('pembayaran.count.stores', items.length));
  return lines;
}

