// toko/pages/FormulirKosong0016.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirKosong0016(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t('toko.summary.help', { amount: fmtRp(total) }));
  lines.push(t('toko.dialog.action'));
  // TODO: t('toko.error.note') belum ada terjemahan untuk mitra
  lines.push(t ('toko.form.caption'));
  return lines;
}

