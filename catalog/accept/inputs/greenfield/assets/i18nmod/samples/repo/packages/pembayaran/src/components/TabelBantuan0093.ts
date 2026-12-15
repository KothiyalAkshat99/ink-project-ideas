// pembayaran/components/TabelBantuan0093.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelBantuan0093(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.footer.notice', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.banner.action', { amount: fmtRp(total) }));
  lines.push(tp('pembayaran.count.vouchers', items.length));
  lines.push(t('pembayaran.error.notice'));
  lines.push(t('pembayaran.empty.help'));
  return lines;
}

