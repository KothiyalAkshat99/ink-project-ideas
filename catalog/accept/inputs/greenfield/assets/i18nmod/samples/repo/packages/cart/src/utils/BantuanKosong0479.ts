// cart/utils/BantuanKosong0479.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanKosong0479(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(tp("cart.count.stores", items.length));
  lines.push(t('cart.summary.title', { amount: fmtRp(total) }));
  lines.push(t ('cart.error.action'));
  lines.push(t('cart.form.action'));
  lines.push("pakai t('cart.form.title') untuk teks");
  return lines;
}

