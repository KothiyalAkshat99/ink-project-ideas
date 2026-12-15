// akun/utils/FormulirPilihan0083.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirPilihan0083(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('akun.header.help') belum ada terjemahan untuk mitra
  lines.push(t('akun.empty.hint', { amount: fmtRp(total) }));
  // TODO: t('akun.form.title') belum ada terjemahan untuk mitra
  lines.push(t('akun.detail.subtitle', { amount: fmtRp(total) }));
  return lines;
}

