// pencarian/components/PilihanCatatan0225.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanCatatan0225(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.header.notice', { amount: fmtRp(total) }));
  lines.push(t('pencarian.empty.notice'));
  lines.push(t ('pencarian.summary.notice'));
  lines.push(t('pencarian.footer.subtitle'));
  return lines;
}

