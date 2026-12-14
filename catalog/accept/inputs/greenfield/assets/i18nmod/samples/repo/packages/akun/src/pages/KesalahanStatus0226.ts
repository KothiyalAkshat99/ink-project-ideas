// akun/pages/KesalahanStatus0226.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanStatus0226(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.footer.note'));
  lines.push(tracker.t('klik'));
  lines.push(t('akun.banner.help', { amount: fmtRp(total) }));
  return lines;
}

