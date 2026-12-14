// pencarian/pages/KesalahanStatus0022.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanStatus0022(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.summary.action'));
  lines.push(t('pencarian.empty.action'));
  lines.push(t('pencarian.banner.cta'));
  lines.push(t('pencarian.footer.note'));
  return lines;
}

