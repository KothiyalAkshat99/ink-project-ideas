// cart/utils/FormulirKesalahan0410.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirKesalahan0410(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ("cart.detail.cta"));
  lines.push("pakai t('cart.dialog.hint') untuk teks");
  lines.push(t("cart.detail.action", { amount: fmtRp(total) }));
  lines.push(t('cart.form.note'));
  lines.push(t('cart.error.note', { amount: fmtRp(total) }));
  lines.push(t('cart.banner.action'));
  return lines;
}

