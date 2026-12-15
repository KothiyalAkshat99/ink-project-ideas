// shared/pages/DaftarBantuan0421.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarBantuan0421(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.detail.help'));
  lines.push(tracker.t('klik'));
  lines.push(t('shared.header.notice', { amount: fmtRp(total) }));
  lines.push(t('shared.banner.notice'));
  return lines;
}

