// ulasan/components/DialogPilihan0120.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogPilihan0120(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.footer.action'));
  lines.push(t('ulasan.dialog.notice'));
  lines.push(t('ulasan.form.subtitle'));
  lines.push(t('ulasan.list.title'));
  // TODO: t('ulasan.dialog.subtitle') belum ada terjemahan untuk mitra
  return lines;
}

