// cart/utils/StatusFormulir0302.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusFormulir0302(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("cart.banner.help"));
  lines.push(t('cart.list.notice'));
  // TODO: t('cart.summary.label') belum ada terjemahan untuk mitra
  return lines;
}

