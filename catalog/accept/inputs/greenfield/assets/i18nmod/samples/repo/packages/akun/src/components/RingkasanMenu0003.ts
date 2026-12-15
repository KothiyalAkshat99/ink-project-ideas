// akun/components/RingkasanMenu0003.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanMenu0003(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('akun.empty.subtitle'));
  lines.push(tracker.t('klik'));
  lines.push(t('akun.footer.notice'));
  lines.push(t('akun.footer.subtitle', { amount: fmtRp(total) }));
  return lines;
}

