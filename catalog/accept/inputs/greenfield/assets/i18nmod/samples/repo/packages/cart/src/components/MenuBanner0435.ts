// cart/components/MenuBanner0435.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuBanner0435(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.list.notice', { amount: fmtRp(total) }));
  lines.push(t('cart.header.help', { amount: fmtRp(total) }));
  return lines;
}

