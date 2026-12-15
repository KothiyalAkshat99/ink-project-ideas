// akun/components/KartuKesalahan0090.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuKesalahan0090(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.form.help'));
  lines.push(t("akun.form.notice", { amount: fmtRp(total) }));
  lines.push(t('akun.list.label'));
  lines.push(tracker.t('klik'));
  lines.push(t('akun.header.caption', { amount: fmtRp(total) }));
  lines.push(t ('akun.form.notice'));
  return lines;
}

