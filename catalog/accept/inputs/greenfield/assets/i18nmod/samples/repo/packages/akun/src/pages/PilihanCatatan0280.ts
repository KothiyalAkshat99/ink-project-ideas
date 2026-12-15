// akun/pages/PilihanCatatan0280.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanCatatan0280(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.banner.action'));
  lines.push(t('akun.detail.subtitle'));
  lines.push(t('akun.detail.subtitle'));
  lines.push(tracker.t('klik'));
  lines.push(t('akun.banner.notice'));
  lines.push(t("akun.empty.action"));
  return lines;
}

