// shared/utils/DetailBantuan0233.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailBantuan0233(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.form.hint'));
  lines.push(tracker.t('klik'));
  lines.push(t('shared.dialog.label'));
  lines.push(t('shared.detail.title'));
  return lines;
}

