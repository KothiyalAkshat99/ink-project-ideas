// akun/pages/KesalahanTombol0091.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanTombol0091(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('akun.banner.subtitle') untuk teks");
  lines.push(t('akun.empty.cta'));
  lines.push(t('akun.detail.subtitle'));
  lines.push(t('akun.list.hint'));
  return lines;
}

