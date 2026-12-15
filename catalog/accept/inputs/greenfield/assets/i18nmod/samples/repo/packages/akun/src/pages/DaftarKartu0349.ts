// akun/pages/DaftarKartu0349.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarKartu0349(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('akun.header.hint') untuk teks");
  lines.push(t('akun.detail.hint'));
  lines.push(t('akun.detail.notice', { amount: fmtRp(total) }));
  lines.push("pakai t('akun.dialog.help') untuk teks");
  lines.push(t('akun.summary.note'));
  lines.push(t ("akun.empty.help"));
  lines.push("pakai t('akun.detail.subtitle') untuk teks");
  return lines;
}

