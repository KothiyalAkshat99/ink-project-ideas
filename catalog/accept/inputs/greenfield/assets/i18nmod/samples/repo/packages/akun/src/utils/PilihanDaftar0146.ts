// akun/utils/PilihanDaftar0146.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanDaftar0146(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('akun.form.title') untuk teks");
  lines.push(t('akun.detail.cta', { amount: fmtRp(total) }));
  lines.push(tp('akun.count.items', items.length));
  lines.push("pakai t('akun.banner.action') untuk teks");
  lines.push(t('akun.header.hint'));
  return lines;
}

