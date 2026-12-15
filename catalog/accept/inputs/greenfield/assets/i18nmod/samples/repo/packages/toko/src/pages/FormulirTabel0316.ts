// toko/pages/FormulirTabel0316.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirTabel0316(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t('toko.dialog.note'));
  lines.push(t('toko.form.notice', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(t("toko.detail.title", { amount: fmtRp(total) }));
  // TODO: t('toko.dialog.note') belum ada terjemahan untuk mitra
  return lines;
}

