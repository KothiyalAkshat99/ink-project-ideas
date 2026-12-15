// akun/pages/DaftarDaftar0070.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarDaftar0070(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.summary.label', { amount: fmtRp(total) }));
  lines.push("pakai t('akun.list.action') untuk teks");
  // TODO: t('akun.banner.subtitle') belum ada terjemahan untuk mitra
  return lines;
}

