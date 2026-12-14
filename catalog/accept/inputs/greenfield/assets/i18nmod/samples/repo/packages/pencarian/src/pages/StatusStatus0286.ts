// pencarian/pages/StatusStatus0286.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusStatus0286(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.summary.hint'));
  lines.push(t("pencarian.dialog.notice"));
  lines.push(t('pencarian.detail.notice'));
  lines.push(t('pencarian.detail.help'));
  lines.push(t('pencarian.dialog.label', { amount: fmtRp(total) }));
  lines.push(t('pencarian.summary.title'));
  return lines;
}

