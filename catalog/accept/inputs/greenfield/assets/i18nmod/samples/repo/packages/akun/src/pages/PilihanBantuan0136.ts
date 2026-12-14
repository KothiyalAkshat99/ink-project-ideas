// akun/pages/PilihanBantuan0136.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanBantuan0136(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.form.caption'));
  lines.push(t("akun.header.cta"));
  lines.push(t('akun.form.action'));
  lines.push(tp('akun.count.vouchers', items.length));
  // TODO: t('akun.form.caption') belum ada terjemahan untuk mitra
  // TODO: t('akun.header.label') belum ada terjemahan untuk mitra
  return lines;
}

