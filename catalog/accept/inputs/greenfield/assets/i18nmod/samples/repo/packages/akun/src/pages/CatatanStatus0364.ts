// akun/pages/CatatanStatus0364.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanStatus0364(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.error.notice'));
  lines.push(tracker.t('klik'));
  lines.push(t('akun.footer.subtitle', { amount: fmtRp(total) }));
  lines.push(tp('akun.count.items', items.length));
  lines.push(t('akun.footer.notice'));
  lines.push(t('akun.empty.action'));
  lines.push(t('akun.summary.cta'));
  return lines;
}

