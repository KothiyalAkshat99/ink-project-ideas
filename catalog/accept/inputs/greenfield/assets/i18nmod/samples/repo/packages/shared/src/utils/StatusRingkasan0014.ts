// shared/utils/StatusRingkasan0014.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusRingkasan0014(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.form.cta'));
  lines.push(t('shared.form.help'));
  lines.push(t ('shared.dialog.hint'));
  lines.push(t('shared.empty.note'));
  return lines;
}

