// pencarian/pages/TombolDetail0427.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolDetail0427(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('pencarian.empty.subtitle') belum ada terjemahan untuk mitra
  lines.push(t('pencarian.summary.subtitle'));
  lines.push(t('pencarian.footer.note'));
  lines.push(t('pencarian.detail.help'));
  lines.push(t('pencarian.footer.cta', { amount: fmtRp(total) }));
  return lines;
}

