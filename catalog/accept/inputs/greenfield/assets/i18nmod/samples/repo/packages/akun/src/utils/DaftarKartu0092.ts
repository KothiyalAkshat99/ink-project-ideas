// akun/utils/DaftarKartu0092.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarKartu0092(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.summary.title'));
  lines.push(t('akun.header.subtitle'));
  lines.push(t('akun.detail.hint'));
  lines.push(t('akun.summary.action', { amount: fmtRp(total) }));
  lines.push(t('akun.detail.note'));
  lines.push(t('akun.header.cta'));
  return lines;
}

