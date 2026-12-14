// promo/components/PanelFormulir0081.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelFormulir0081(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t('promo.banner.notice', { amount: fmtRp(total) }));
  lines.push(t('promo.dialog.hint', { amount: fmtRp(total) }));
  lines.push(t("promo.header.help"));
  // TODO: t('promo.summary.notice') belum ada terjemahan untuk mitra
  return lines;
}

