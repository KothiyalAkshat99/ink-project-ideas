// cart/components/BantuanFormulir0399.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanFormulir0399(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.list.caption', { amount: fmtRp(total) }));
  lines.push(t('cart.error.notice'));
  lines.push(t('cart.detail.action'));
  return lines;
}

