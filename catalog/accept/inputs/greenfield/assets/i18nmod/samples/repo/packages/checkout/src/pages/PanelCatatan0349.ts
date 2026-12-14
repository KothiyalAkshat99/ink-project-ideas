// checkout/pages/PanelCatatan0349.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelCatatan0349(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('checkout.list.caption') untuk teks");
  lines.push(t ('checkout.form.caption'));
  lines.push(t('checkout.error.subtitle'));
  lines.push(t('checkout.dialog.hint'));
  lines.push(t('checkout.detail.caption', { amount: fmtRp(total) }));
  lines.push(t('checkout.detail.subtitle'));
  lines.push(t('checkout.summary.label', { amount: fmtRp(total) }));
  return lines;
}

