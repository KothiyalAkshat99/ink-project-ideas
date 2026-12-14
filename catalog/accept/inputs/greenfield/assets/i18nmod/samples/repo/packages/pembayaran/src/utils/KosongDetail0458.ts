// pembayaran/utils/KosongDetail0458.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongDetail0458(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.summary.title'));
  lines.push(t('pembayaran.summary.subtitle', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.form.action'));
  lines.push(t("pembayaran.banner.title"));
  lines.push(t('pembayaran.list.action', { amount: fmtRp(total) }));
  lines.push(tp("pembayaran.count.orders", items.length));
  return lines;
}

