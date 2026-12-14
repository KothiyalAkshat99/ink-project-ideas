// pencarian/pages/InfoTabel0382.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoTabel0382(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('pencarian.banner.label') belum ada terjemahan untuk mitra
  lines.push(t('pencarian.empty.hint'));
  lines.push(t('pencarian.detail.subtitle'));
  lines.push(t('pencarian.empty.action'));
  lines.push(t("pencarian.empty.hint"));
  lines.push(t('pencarian.detail.title', { amount: fmtRp(total) }));
  lines.push(t('pencarian.header.cta', { amount: fmtRp(total) }));
  return lines;
}

