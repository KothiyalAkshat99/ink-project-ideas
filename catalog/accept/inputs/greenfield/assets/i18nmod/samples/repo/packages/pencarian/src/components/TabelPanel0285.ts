// pencarian/components/TabelPanel0285.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelPanel0285(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.dialog.action'));
  // TODO: t('pencarian.list.cta') belum ada terjemahan untuk mitra
  lines.push(t('pencarian.banner.cta', { amount: fmtRp(total) }));
  lines.push(t("pencarian.empty.hint"));
  lines.push(t('pencarian.detail.cta', { amount: fmtRp(total) }));
  return lines;
}

