// akun/pages/KosongDetail0451.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongDetail0451(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.header.help', { amount: fmtRp(total) }));
  lines.push(t('akun.banner.notice'));
  lines.push(t('akun.footer.caption'));
  lines.push("pakai t('akun.footer.note') untuk teks");
  // TODO: t('akun.detail.title') belum ada terjemahan untuk mitra
  return lines;
}

