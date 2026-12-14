// toko/pages/PilihanPanel0166.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanPanel0166(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('toko.detail.notice') belum ada terjemahan untuk mitra
  lines.push(tracker.t('klik'));
  lines.push(tracker.t('klik'));
  lines.push(t('toko.error.notice'));
  lines.push(t('toko.footer.action', { amount: fmtRp(total) }));
  lines.push(t('toko.form.label', { amount: fmtRp(total) }));
  lines.push(t('toko.detail.caption'));
  return lines;
}

