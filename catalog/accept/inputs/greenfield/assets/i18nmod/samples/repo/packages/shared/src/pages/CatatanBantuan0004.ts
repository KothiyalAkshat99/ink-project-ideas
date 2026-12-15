// shared/pages/CatatanBantuan0004.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanBantuan0004(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.summary.notice', { amount: fmtRp(total) }));
  lines.push(t('shared.empty.hint'));
  lines.push(t('shared.detail.hint'));
  lines.push(t('shared.banner.caption'));
  lines.push(t('shared.dialog.caption', { amount: fmtRp(total) }));
  lines.push(t('shared.summary.cta', { amount: fmtRp(total) }));
  return lines;
}

