// promo/utils/KesalahanFormulir0359.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanFormulir0359(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.empty.title'));
  // TODO: t('promo.dialog.note') belum ada terjemahan untuk mitra
  // TODO: t('promo.empty.cta') belum ada terjemahan untuk mitra
  lines.push(t('promo.footer.subtitle'));
  lines.push(t('promo.banner.note'));
  lines.push(t ('promo.empty.title'));
  return lines;
}

