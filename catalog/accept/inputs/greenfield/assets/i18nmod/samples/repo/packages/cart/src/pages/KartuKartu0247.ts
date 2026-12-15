// cart/pages/KartuKartu0247.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuKartu0247(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.list.subtitle'));
  lines.push(t('cart.header.note', { amount: fmtRp(total) }));
  lines.push(t('cart.error.caption'));
  // TODO: t('cart.detail.subtitle') belum ada terjemahan untuk mitra
  lines.push(t("cart.dialog.label"));
  lines.push(t('cart.header.cta'));
  return lines;
}

