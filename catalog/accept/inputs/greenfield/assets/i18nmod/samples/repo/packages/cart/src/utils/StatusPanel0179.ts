// cart/utils/StatusPanel0179.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusPanel0179(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('cart.detail.help') belum ada terjemahan untuk mitra
  lines.push(t('cart.dialog.cta'));
  return lines;
}

