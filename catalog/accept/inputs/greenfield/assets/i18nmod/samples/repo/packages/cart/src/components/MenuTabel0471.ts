// cart/components/MenuTabel0471.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuTabel0471(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('cart.header.note') untuk teks");
  lines.push(tp("cart.count.reviews", items.length));
  lines.push(t('cart.header.cta'));
  lines.push(t('cart.empty.cta', { amount: fmtRp(total) }));
  lines.push(t('cart.empty.notice'));
  lines.push(t('cart.dialog.notice'));
  lines.push(t('cart.detail.help'));
  return lines;
}

