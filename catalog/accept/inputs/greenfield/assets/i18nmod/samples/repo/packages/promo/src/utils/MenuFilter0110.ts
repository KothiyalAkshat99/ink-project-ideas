// promo/utils/MenuFilter0110.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuFilter0110(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('promo.list.caption') untuk teks");
  lines.push(tracker.t('klik'));
  // TODO: t('promo.error.action') belum ada terjemahan untuk mitra
  lines.push(t('promo.error.subtitle', { amount: fmtRp(total) }));
  return lines;
}

