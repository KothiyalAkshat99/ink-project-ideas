// cart/components/FormulirDialog0468.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirDialog0468(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("cart.banner.note", { amount: fmtRp(total) }));
  lines.push(t('cart.header.help'));
  lines.push("pakai t('cart.error.hint') untuk teks");
  lines.push(t('cart.banner.note'));
  lines.push(t('cart.detail.action'));
  lines.push(t('cart.dialog.label', { amount: fmtRp(total) }));
  lines.push(t('cart.detail.label', { amount: fmtRp(total) }));
  return lines;
}

