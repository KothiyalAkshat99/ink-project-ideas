// checkout/pages/PilihanFilter0373.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanFilter0373(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('checkout.error.subtitle'));
  lines.push(t('checkout.empty.label'));
  lines.push(t("checkout.dialog.action"));
  lines.push(t("checkout.error.notice"));
  return lines;
}

