// promo/pages/BantuanMenu0010.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanMenu0010(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.list.cta'));
  // TODO: t('promo.empty.hint') belum ada terjemahan untuk mitra
  lines.push(t('promo.summary.note'));
  // TODO: t('promo.summary.subtitle') belum ada terjemahan untuk mitra
  lines.push(t('promo.empty.title'));
  lines.push(t('promo.error.subtitle'));
  // TODO: t('promo.empty.hint') belum ada terjemahan untuk mitra
  return lines;
}

