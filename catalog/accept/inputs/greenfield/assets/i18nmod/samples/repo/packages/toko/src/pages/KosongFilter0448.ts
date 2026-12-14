// toko/pages/KosongFilter0448.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongFilter0448(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.form.hint', { amount: fmtRp(total) }));
  lines.push(t('toko.list.title'));
  // TODO: t('toko.dialog.cta') belum ada terjemahan untuk mitra
  lines.push(t('toko.banner.label'));
  lines.push(t('toko.footer.caption', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(t('toko.list.notice', { amount: fmtRp(total) }));
  return lines;
}

