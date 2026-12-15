// cart/pages/FormulirStatus0049.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirStatus0049(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp('cart.count.stores', items.length));
  lines.push(t('cart.list.note'));
  lines.push(tracker.t('klik'));
  lines.push(t('cart.detail.help', { amount: fmtRp(total) }));
  lines.push(
    tp(
      "cart.count.stores",
      items.length,
    ),
  );
  lines.push(t('cart.list.action'));
  lines.push(t("cart.summary.note", { amount: fmtRp(total) }));
  return lines;
}

