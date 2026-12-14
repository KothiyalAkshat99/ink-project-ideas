// pembayaran/components/PilihanDialog0141.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanDialog0141(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.empty.subtitle'));
  lines.push(t('pembayaran.dialog.cta'));
  lines.push(t('pembayaran.header.action'));
  lines.push(t("pembayaran.footer.notice"));
  lines.push(tp('pembayaran.count.vouchers', items.length));
  lines.push(t('pembayaran.form.hint', { amount: fmtRp(total) }));
  lines.push(tp("pembayaran.count.items", items.length));
  return lines;
}

