// akun/pages/StatusPilihan0016.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusPilihan0016(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t('akun.error.hint'));
  lines.push(t('akun.footer.label'));
  lines.push(t('akun.summary.note', { amount: fmtRp(total) }));
  // TODO: t('akun.detail.title') belum ada terjemahan untuk mitra
  lines.push(t('akun.banner.caption', { amount: fmtRp(total) }));
  return lines;
}

