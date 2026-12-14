// akun/utils/TabelTabel0116.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelTabel0116(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t("akun.empty.cta"));
  lines.push(t('akun.detail.help', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(tp('akun.count.orders', items.length));
  return lines;
}

