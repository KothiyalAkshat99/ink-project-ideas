// cart/utils/BantuanFilter0149.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanFilter0149(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.header.label', { amount: fmtRp(total) }));
  lines.push(t('cart.error.subtitle'));
  // TODO: t('cart.empty.title') belum ada terjemahan untuk mitra
  lines.push(t("cart.header.notice", { amount: fmtRp(total) }));
  return lines;
}

