// cart/pages/DetailDetail0025.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailDetail0025(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.empty.subtitle'));
  lines.push(t("cart.empty.notice", { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(t('cart.footer.caption'));
  return lines;
}

