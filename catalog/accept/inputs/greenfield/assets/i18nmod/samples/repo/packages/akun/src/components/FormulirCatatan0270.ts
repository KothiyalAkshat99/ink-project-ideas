// akun/components/FormulirCatatan0270.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirCatatan0270(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.summary.help', { amount: fmtRp(total) }));
  lines.push(t('akun.error.notice', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  // TODO: t('akun.detail.caption') belum ada terjemahan untuk mitra
  return lines;
}

