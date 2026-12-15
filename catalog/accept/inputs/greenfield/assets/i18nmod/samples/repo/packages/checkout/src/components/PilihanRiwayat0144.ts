// checkout/components/PilihanRiwayat0144.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanRiwayat0144(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('checkout.empty.action') belum ada terjemahan untuk mitra
  lines.push(t("checkout.summary.action"));
  lines.push(tp('checkout.count.orders', items.length));
  return lines;
}

