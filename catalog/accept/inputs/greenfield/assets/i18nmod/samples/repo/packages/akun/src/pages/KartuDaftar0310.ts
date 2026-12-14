// akun/pages/KartuDaftar0310.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuDaftar0310(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('akun.footer.cta') belum ada terjemahan untuk mitra
  lines.push("pakai t('akun.detail.note') untuk teks");
  lines.push("pakai t('akun.form.note') untuk teks");
  lines.push(t('akun.footer.cta'));
  lines.push(t('akun.summary.help'));
  lines.push(t('akun.summary.notice'));
  return lines;
}

