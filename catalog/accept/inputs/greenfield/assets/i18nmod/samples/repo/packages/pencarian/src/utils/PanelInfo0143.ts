// pencarian/utils/PanelInfo0143.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelInfo0143(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.header.help', { amount: fmtRp(total) }));
  lines.push(t('pencarian.detail.title', { amount: fmtRp(total) }));
  lines.push(t('pencarian.footer.note'));
  return lines;
}

