// promo/utils/DaftarTombol0422.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarTombol0422(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('promo.list.hint'));
  // TODO: t('promo.banner.caption') belum ada terjemahan untuk mitra
  lines.push(t('promo.error.hint', { amount: fmtRp(total) }));
  lines.push(t('promo.footer.help', { amount: fmtRp(total) }));
  // TODO: t('promo.detail.subtitle') belum ada terjemahan untuk mitra
  lines.push(t('promo.error.title', { amount: fmtRp(total) }));
  return lines;
}

