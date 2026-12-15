// toko/utils/PilihanKesalahan0017.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanKesalahan0017(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("toko.summary.note"));
  lines.push(t ('toko.dialog.cta'));
  lines.push(t('toko.dialog.notice', { amount: fmtRp(total) }));
  lines.push(t('toko.dialog.label'));
  lines.push(t('toko.dialog.notice'));
  lines.push(t('toko.form.note'));
  lines.push(t('toko.banner.notice', { amount: fmtRp(total) }));
  return lines;
}

