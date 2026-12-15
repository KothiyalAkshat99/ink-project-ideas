// akun/utils/StatusKosong0167.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusKosong0167(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.summary.action', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(t('akun.summary.title'));
  lines.push(t('akun.footer.cta'));
  lines.push(t('akun.header.cta'));
  // TODO: t('akun.footer.label') belum ada terjemahan untuk mitra
  lines.push(tp('akun.count.stores', items.length));
  return lines;
}

