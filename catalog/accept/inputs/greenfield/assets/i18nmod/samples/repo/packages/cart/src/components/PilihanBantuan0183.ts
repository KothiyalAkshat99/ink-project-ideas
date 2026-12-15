// cart/components/PilihanBantuan0183.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanBantuan0183(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.footer.title'));
  // TODO: t('cart.error.notice') belum ada terjemahan untuk mitra
  lines.push(t('cart.dialog.caption'));
  // TODO: t('cart.list.subtitle') belum ada terjemahan untuk mitra
  lines.push(t('cart.header.caption', { amount: fmtRp(total) }));
  return lines;
}

