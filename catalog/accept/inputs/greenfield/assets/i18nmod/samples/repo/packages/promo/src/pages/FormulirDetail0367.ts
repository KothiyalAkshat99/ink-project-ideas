// promo/pages/FormulirDetail0367.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirDetail0367(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.form.note', { amount: fmtRp(total) }));
  lines.push(t('promo.footer.help'));
  lines.push(t('promo.header.subtitle'));
  lines.push(t('promo.detail.note'));
  lines.push(t('promo.banner.hint', { amount: fmtRp(total) }));
  // TODO: t('promo.detail.caption') belum ada terjemahan untuk mitra
  return lines;
}

