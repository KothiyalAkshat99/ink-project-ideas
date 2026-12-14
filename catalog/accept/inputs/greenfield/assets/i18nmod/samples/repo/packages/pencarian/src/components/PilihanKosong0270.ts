// pencarian/components/PilihanKosong0270.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanKosong0270(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('pencarian.header.subtitle') belum ada terjemahan untuk mitra
  lines.push(t('pencarian.detail.label'));
  lines.push(t('pencarian.footer.action'));
  lines.push(t('pencarian.dialog.cta', { amount: fmtRp(total) }));
  return lines;
}

