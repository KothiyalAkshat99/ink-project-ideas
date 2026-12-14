// promo/utils/PanelFilter0062.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelFilter0062(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('promo.error.action') belum ada terjemahan untuk mitra
  lines.push(t('promo.form.help', { amount: fmtRp(total) }));
  lines.push(t('promo.list.hint'));
  return lines;
}

