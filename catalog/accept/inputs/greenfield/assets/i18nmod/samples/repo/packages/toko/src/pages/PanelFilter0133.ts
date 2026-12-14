// toko/pages/PanelFilter0133.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelFilter0133(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.detail.label', { amount: fmtRp(total) }));
  lines.push(t('toko.banner.action'));
  lines.push(t('toko.empty.hint'));
  return lines;
}

