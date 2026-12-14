// akun/utils/StatusBanner0425.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusBanner0425(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.dialog.hint'));
  lines.push(t('akun.banner.help'));
  lines.push(t('akun.footer.action'));
  lines.push(t("akun.error.notice"));
  lines.push(t('akun.list.subtitle'));
  lines.push(t ('akun.dialog.title'));
  return lines;
}

