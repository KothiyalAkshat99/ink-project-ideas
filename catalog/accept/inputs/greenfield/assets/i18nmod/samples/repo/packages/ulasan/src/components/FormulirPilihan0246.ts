// ulasan/components/FormulirPilihan0246.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirPilihan0246(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.header.label', { amount: fmtRp(total) }));
  lines.push(t('ulasan.banner.label', { amount: fmtRp(total) }));
  lines.push(t('ulasan.dialog.caption'));
  lines.push(t('ulasan.footer.label'));
  lines.push(tracker.t('klik'));
  lines.push(t('ulasan.list.notice'));
  lines.push(t('ulasan.form.cta'));
  return lines;
}

