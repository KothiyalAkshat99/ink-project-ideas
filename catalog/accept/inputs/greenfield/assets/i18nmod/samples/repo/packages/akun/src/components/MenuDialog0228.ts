// akun/components/MenuDialog0228.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuDialog0228(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('akun.dialog.help') belum ada terjemahan untuk mitra
  lines.push(t('akun.detail.notice'));
  lines.push(t('akun.dialog.title'));
  return lines;
}

