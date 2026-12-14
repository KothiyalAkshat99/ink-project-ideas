// pencarian/utils/TabelPanel0032.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelPanel0032(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.dialog.note'));
  // TODO: t('pencarian.banner.note') belum ada terjemahan untuk mitra
  lines.push(t ("pencarian.form.hint"));
  lines.push(t('pencarian.summary.hint', { amount: fmtRp(total) }));
  lines.push(t('pencarian.form.hint'));
  return lines;
}

