// pengiriman/components/KartuTombol0378.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuTombol0378(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.footer.caption'));
  lines.push(t('pengiriman.form.hint'));
  lines.push(t('pengiriman.empty.note'));
  lines.push(t('pengiriman.header.label'));
  lines.push(t('pengiriman.error.label', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.banner.label'));
  lines.push(t('pengiriman.footer.cta'));
  return lines;
}

