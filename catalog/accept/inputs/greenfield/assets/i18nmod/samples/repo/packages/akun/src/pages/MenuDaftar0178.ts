// akun/pages/MenuDaftar0178.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuDaftar0178(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('akun.empty.notice') belum ada terjemahan untuk mitra
  lines.push(t('akun.header.cta'));
  lines.push(t('akun.header.subtitle', { amount: fmtRp(total) }));
  return lines;
}

