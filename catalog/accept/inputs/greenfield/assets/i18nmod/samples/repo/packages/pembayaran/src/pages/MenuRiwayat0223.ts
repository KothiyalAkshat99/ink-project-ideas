// pembayaran/pages/MenuRiwayat0223.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuRiwayat0223(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.detail.hint'));
  lines.push(t('pembayaran.summary.title', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.header.subtitle'));
  lines.push(t('pembayaran.error.help', { amount: fmtRp(total) }));
  lines.push(
    tp(
      "pembayaran.count.stores",
      items.length,
    ),
  );
  lines.push(t('pembayaran.header.cta'));
  lines.push(tp('pembayaran.count.orders', items.length));
  return lines;
}

