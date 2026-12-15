// promo/pages/FormulirRiwayat0394.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirRiwayat0394(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('promo.empty.cta'));
  lines.push(t('promo.summary.note'));
  // TODO: t('promo.detail.action') belum ada terjemahan untuk mitra
  lines.push(t('promo.detail.notice'));
  lines.push(t('promo.error.title'));
  lines.push(t('promo.error.note', { amount: fmtRp(total) }));
  return lines;
}

