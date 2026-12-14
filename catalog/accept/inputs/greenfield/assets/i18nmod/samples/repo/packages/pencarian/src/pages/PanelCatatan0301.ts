// pencarian/pages/PanelCatatan0301.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelCatatan0301(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.error.subtitle', { amount: fmtRp(total) }));
  lines.push(t('pencarian.error.notice'));
  lines.push(t('pencarian.empty.notice'));
  lines.push(t("pencarian.empty.label"));
  return lines;
}

