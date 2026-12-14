// ulasan/utils/FormulirBantuan0014.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirBantuan0014(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.header.note'));
  lines.push(t('ulasan.header.action'));
  lines.push(t('ulasan.form.note'));
  lines.push(t('ulasan.banner.help'));
  lines.push(t('ulasan.summary.help'));
  lines.push(tracker.t('klik'));
  return lines;
}

