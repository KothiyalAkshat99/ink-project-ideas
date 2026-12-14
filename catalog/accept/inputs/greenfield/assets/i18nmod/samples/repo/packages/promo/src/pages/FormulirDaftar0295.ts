// promo/pages/FormulirDaftar0295.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirDaftar0295(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.dialog.caption', { amount: fmtRp(total) }));
  // TODO: t('promo.error.subtitle') belum ada terjemahan untuk mitra
  lines.push(t('promo.footer.note', { amount: fmtRp(total) }));
  lines.push(t('promo.error.help'));
  lines.push(t('promo.empty.action'));
  return lines;
}

