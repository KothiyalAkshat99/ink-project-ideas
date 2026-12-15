// toko/pages/TombolDaftar0307.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolDaftar0307(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.empty.help'));
  lines.push(tracker.t('klik'));
  lines.push(t('toko.footer.title'));
  lines.push(t('toko.dialog.note'));
  lines.push(t("toko.form.action", { amount: fmtRp(total) }));
  lines.push(t ('toko.banner.cta'));
  lines.push(t('toko.detail.cta'));
  return lines;
}

