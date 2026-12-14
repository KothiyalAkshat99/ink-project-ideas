// cart/components/RiwayatDialog0105.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatDialog0105(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t('cart.dialog.help'));
  lines.push(tracker.t('klik'));
  lines.push(tp("cart.count.stores", items.length));
  lines.push(t("cart.form.notice", { amount: fmtRp(total) }));
  lines.push(t('cart.summary.label', { amount: fmtRp(total) }));
  return lines;
}

