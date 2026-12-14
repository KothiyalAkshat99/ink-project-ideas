// akun/pages/DialogFilter0385.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogFilter0385(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.banner.cta', { amount: fmtRp(total) }));
  lines.push("pakai t('akun.form.label') untuk teks");
  lines.push(t('akun.header.caption', { amount: fmtRp(total) }));
  lines.push(t('akun.error.note'));
  return lines;
}

