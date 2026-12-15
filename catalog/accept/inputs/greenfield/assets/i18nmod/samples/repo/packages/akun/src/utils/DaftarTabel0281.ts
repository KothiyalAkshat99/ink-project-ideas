// akun/utils/DaftarTabel0281.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarTabel0281(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.error.action'));
  lines.push(t ('akun.summary.help'));
  lines.push(t('akun.error.hint'));
  lines.push(t('akun.banner.title'));
  lines.push("pakai t('akun.form.title') untuk teks");
  lines.push(t('akun.header.hint'));
  lines.push(t ('akun.detail.caption'));
  return lines;
}

