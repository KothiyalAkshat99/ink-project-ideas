// cart/utils/BannerKartu0131.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerKartu0131(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.header.help', { amount: fmtRp(total) }));
  lines.push(t('cart.detail.caption'));
  lines.push(t('cart.header.title', { amount: fmtRp(total) }));
  lines.push(t('cart.banner.note'));
  lines.push(t('cart.error.title'));
  lines.push(t('cart.dialog.action', { amount: fmtRp(total) }));
  // TODO: t('cart.dialog.hint') belum ada terjemahan untuk mitra
  return lines;
}

