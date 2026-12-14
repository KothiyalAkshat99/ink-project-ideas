// akun/components/DaftarDialog0177.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarDialog0177(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('akun.empty.cta') belum ada terjemahan untuk mitra
  lines.push(t('akun.form.action'));
  lines.push(t('akun.dialog.subtitle'));
  // TODO: t('akun.summary.cta') belum ada terjemahan untuk mitra
  lines.push(t('akun.dialog.title'));
  lines.push(t('akun.form.subtitle', { amount: fmtRp(total) }));
  return lines;
}

