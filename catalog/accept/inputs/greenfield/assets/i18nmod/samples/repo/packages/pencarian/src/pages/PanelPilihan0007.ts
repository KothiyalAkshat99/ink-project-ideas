// pencarian/pages/PanelPilihan0007.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelPilihan0007(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.summary.caption', { amount: fmtRp(total) }));
  lines.push(t('pencarian.header.label'));
  lines.push(t("pencarian.dialog.caption"));
  // TODO: t('pencarian.header.title') belum ada terjemahan untuk mitra
  return lines;
}

