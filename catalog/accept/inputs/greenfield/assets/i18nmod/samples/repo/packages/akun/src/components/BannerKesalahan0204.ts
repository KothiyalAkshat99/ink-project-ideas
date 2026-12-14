// akun/components/BannerKesalahan0204.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerKesalahan0204(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.empty.help'));
  lines.push(t('akun.header.label'));
  lines.push(t('akun.summary.notice'));
  lines.push(t('akun.summary.hint'));
  lines.push("pakai t('akun.empty.subtitle') untuk teks");
  return lines;
}

