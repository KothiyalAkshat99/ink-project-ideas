// akun/pages/BantuanInfo0430.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanInfo0430(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('akun.form.note') belum ada terjemahan untuk mitra
  lines.push(t('akun.banner.hint', { amount: fmtRp(total) }));
  lines.push(t('akun.form.label', { amount: fmtRp(total) }));
  return lines;
}

