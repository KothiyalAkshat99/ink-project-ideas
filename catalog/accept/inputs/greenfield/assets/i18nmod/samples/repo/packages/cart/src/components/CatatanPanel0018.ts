// cart/components/CatatanPanel0018.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanPanel0018(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t(`shipping.courier.${status}`));
  lines.push(t ('cart.summary.label'));
  lines.push(t('cart.empty.hint'));
  return lines;
}

