// akun/utils/PilihanBantuan0347.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanBantuan0347(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.detail.help'));
  // TODO: t('akun.list.action') belum ada terjemahan untuk mitra
  lines.push(t('akun.detail.cta'));
  lines.push(t('akun.header.label'));
  lines.push(t('akun.dialog.notice'));
  return lines;
}

