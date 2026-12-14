// cart/pages/MenuRingkasan0361.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuRingkasan0361(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.header.hint'));
  lines.push(t('cart.dialog.action'));
  lines.push(t('cart.dialog.subtitle'));
  return lines;
}

