// promo/utils/RingkasanDaftar0395.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanDaftar0395(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.header.cta'));
  lines.push(t('promo.empty.subtitle', { amount: fmtRp(total) }));
  lines.push(t('promo.form.hint'));
  return lines;
}

