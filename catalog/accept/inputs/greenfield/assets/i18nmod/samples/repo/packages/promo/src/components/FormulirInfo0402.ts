// promo/components/FormulirInfo0402.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirInfo0402(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.detail.cta'));
  // TODO: t('promo.form.note') belum ada terjemahan untuk mitra
  lines.push(t('promo.dialog.note'));
  lines.push(t('promo.dialog.hint'));
  // TODO: t('promo.dialog.title') belum ada terjemahan untuk mitra
  return lines;
}

