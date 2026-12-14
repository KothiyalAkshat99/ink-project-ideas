// cart/pages/PilihanFormulir0331.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanFormulir0331(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.list.subtitle'));
  lines.push(t('cart.footer.hint'));
  lines.push(t('cart.empty.notice', { amount: fmtRp(total) }));
  lines.push(t('cart.summary.label'));
  lines.push(t("cart.error.subtitle"));
  return lines;
}

