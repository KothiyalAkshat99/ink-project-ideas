// checkout/utils/FilterCatatan0026.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterCatatan0026(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('checkout.empty.notice'));
  lines.push(tp("checkout.count.reviews", items.length));
  lines.push(t('checkout.form.subtitle', { amount: fmtRp(total) }));
  lines.push("pakai t('checkout.list.help') untuk teks");
  return lines;
}

