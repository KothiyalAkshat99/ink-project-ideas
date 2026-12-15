// cart/pages/PanelDetail0322.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelDetail0322(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.empty.note', { amount: fmtRp(total) }));
  lines.push(t('cart.form.label', { amount: fmtRp(total) }));
  lines.push(t('cart.header.subtitle'));
  lines.push("pakai t('cart.dialog.caption') untuk teks");
  return lines;
}

