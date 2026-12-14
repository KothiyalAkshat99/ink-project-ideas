// cart/pages/KartuDialog0184.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuDialog0184(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.empty.help'));
  lines.push(tracker.t('klik'));
  lines.push(t('cart.banner.cta'));
  lines.push(t('cart.empty.notice'));
  lines.push(t ('cart.list.cta'));
  lines.push(t('cart.list.hint'));
  lines.push(t('cart.detail.label'));
  return lines;
}

