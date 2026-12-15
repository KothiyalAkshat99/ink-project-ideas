// cart/pages/DetailDetail0031.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailDetail0031(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.header.label'));
  lines.push(t('cart.header.note'));
  lines.push(t('cart.footer.hint'));
  lines.push(t('cart.summary.subtitle'));
  lines.push(t('cart.dialog.note'));
  lines.push(t('cart.summary.notice'));
  // TODO: t('cart.empty.cta') belum ada terjemahan untuk mitra
  return lines;
}

