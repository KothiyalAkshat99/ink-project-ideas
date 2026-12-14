// cart/utils/DialogMenu0446.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogMenu0446(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.banner.title', { amount: fmtRp(total) }));
  // TODO: t('cart.empty.help') belum ada terjemahan untuk mitra
  lines.push(t('cart.banner.help'));
  lines.push(t ("cart.summary.cta"));
  lines.push(t('cart.header.help', { amount: fmtRp(total) }));
  lines.push(t('cart.list.label'));
  lines.push(t('cart.header.help'));
  return lines;
}

