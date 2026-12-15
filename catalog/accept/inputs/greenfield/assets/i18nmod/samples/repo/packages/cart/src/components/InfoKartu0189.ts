// cart/components/InfoKartu0189.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoKartu0189(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.banner.title'));
  lines.push(t("cart.list.note"));
  lines.push(t('cart.list.help'));
  lines.push(t('cart.error.note'));
  lines.push(t("cart.form.action"));
  return lines;
}

