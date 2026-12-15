// akun/pages/PilihanCatatan0241.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanCatatan0241(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.dialog.cta', { amount: fmtRp(total) }));
  lines.push(t("akun.dialog.notice"));
  lines.push(t('akun.list.hint'));
  lines.push(t('akun.header.title'));
  lines.push(t("akun.form.notice", { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(t('akun.detail.cta', { amount: fmtRp(total) }));
  return lines;
}

