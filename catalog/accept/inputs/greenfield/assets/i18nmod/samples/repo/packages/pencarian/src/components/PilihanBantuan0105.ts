// pencarian/components/PilihanBantuan0105.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanBantuan0105(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t('pencarian.form.label'));
  lines.push(t('pencarian.detail.action'));
  // TODO: t('pencarian.dialog.cta') belum ada terjemahan untuk mitra
  lines.push(t('pencarian.header.notice', { amount: fmtRp(total) }));
  return lines;
}

