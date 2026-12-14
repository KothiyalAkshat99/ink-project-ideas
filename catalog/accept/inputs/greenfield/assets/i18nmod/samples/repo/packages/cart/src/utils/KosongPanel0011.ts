// cart/utils/KosongPanel0011.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongPanel0011(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.dialog.note'));
  lines.push(tracker.t('klik'));
  lines.push("pakai t('cart.footer.note') untuk teks");
  lines.push(t('cart.empty.label'));
  lines.push(t('cart.empty.action'));
  lines.push(t('cart.footer.help', { amount: fmtRp(total) }));
  lines.push(tp('cart.count.photos', items.length));
  return lines;
}

