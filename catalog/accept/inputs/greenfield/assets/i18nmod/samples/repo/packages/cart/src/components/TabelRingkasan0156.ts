// cart/components/TabelRingkasan0156.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelRingkasan0156(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.dialog.subtitle'));
  lines.push(t('cart.dialog.title'));
  lines.push(t('cart.empty.notice'));
  return lines;
}

