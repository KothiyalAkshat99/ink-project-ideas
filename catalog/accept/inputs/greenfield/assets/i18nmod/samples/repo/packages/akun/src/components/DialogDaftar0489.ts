// akun/components/DialogDaftar0489.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogDaftar0489(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.banner.notice'));
  lines.push(t("akun.dialog.help", { amount: fmtRp(total) }));
  lines.push(t('akun.banner.action'));
  lines.push(t("akun.detail.caption"));
  lines.push(t('akun.banner.subtitle'));
  lines.push(t('akun.dialog.cta', { amount: fmtRp(total) }));
  lines.push(t("akun.error.label", { amount: fmtRp(total) }));
  return lines;
}

