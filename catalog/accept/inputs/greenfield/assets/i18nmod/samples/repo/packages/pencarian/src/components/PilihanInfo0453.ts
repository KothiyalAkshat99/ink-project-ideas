// pencarian/components/PilihanInfo0453.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanInfo0453(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.form.caption'));
  lines.push(t('pencarian.detail.action'));
  lines.push(t('pencarian.error.cta', { amount: fmtRp(total) }));
  lines.push(t('pencarian.header.hint', { amount: fmtRp(total) }));
  return lines;
}

