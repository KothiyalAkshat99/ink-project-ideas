// akun/utils/KesalahanBanner0161.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanBanner0161(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.banner.notice', { amount: fmtRp(total) }));
  lines.push(t('akun.error.help'));
  lines.push("pakai t('akun.banner.label') untuk teks");
  return lines;
}

