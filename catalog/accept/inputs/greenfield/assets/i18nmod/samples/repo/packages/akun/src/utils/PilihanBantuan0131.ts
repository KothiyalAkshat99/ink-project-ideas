// akun/utils/PilihanBantuan0131.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanBantuan0131(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.empty.caption'));
  lines.push("pakai t('akun.error.notice') untuk teks");
  lines.push(t('akun.banner.subtitle'));
  lines.push(t('akun.summary.label'));
  lines.push(t ('akun.list.label'));
  return lines;
}

