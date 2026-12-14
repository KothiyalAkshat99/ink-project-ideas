// cart/utils/KosongMenu0329.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongMenu0329(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('cart.list.action') untuk teks");
  lines.push(t ('cart.header.label'));
  lines.push(t('cart.summary.hint', { amount: fmtRp(total) }));
  lines.push(t('cart.form.title'));
  lines.push(t('cart.summary.cta'));
  lines.push(t('cart.list.note'));
  return lines;
}

