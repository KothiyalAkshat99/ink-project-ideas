// checkout/utils/TombolKesalahan0182.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolKesalahan0182(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.dialog.title'));
  lines.push(tracker.t('klik'));
  lines.push(t('checkout.dialog.note', { amount: fmtRp(total) }));
  lines.push(tp("checkout.count.vouchers", items.length));
  return lines;
}

