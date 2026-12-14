// cart/components/BantuanDialog0162.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanDialog0162(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.summary.subtitle'));
  lines.push(t('cart.error.note', { amount: fmtRp(total) }));
  lines.push(t('cart.summary.subtitle'));
  lines.push(tracker.t('klik'));
  return lines;
}

