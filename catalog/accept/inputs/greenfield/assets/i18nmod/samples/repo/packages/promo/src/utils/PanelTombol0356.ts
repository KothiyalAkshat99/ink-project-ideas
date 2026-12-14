// promo/utils/PanelTombol0356.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelTombol0356(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.summary.cta'));
  // TODO: t('promo.form.notice') belum ada terjemahan untuk mitra
  lines.push(t('promo.header.action'));
  lines.push(t('promo.list.note'));
  lines.push(t('promo.detail.action'));
  // TODO: t('promo.list.title') belum ada terjemahan untuk mitra
  lines.push(t('promo.detail.hint'));
  return lines;
}

