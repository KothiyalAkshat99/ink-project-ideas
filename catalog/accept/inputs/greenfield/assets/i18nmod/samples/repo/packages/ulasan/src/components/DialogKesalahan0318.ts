// ulasan/components/DialogKesalahan0318.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogKesalahan0318(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.summary.subtitle', { amount: fmtRp(total) }));
  // TODO: t('ulasan.error.notice') belum ada terjemahan untuk mitra
  lines.push(t('ulasan.summary.label'));
  lines.push(t ('ulasan.list.title'));
  lines.push(t('ulasan.form.action'));
  return lines;
}

