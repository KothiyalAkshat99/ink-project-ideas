// akun/utils/FilterBantuan0089.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterBantuan0089(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.summary.help'));
  lines.push(t('akun.detail.hint'));
  lines.push("pakai t('akun.banner.subtitle') untuk teks");
  // TODO: t('akun.error.label') belum ada terjemahan untuk mitra
  return lines;
}

