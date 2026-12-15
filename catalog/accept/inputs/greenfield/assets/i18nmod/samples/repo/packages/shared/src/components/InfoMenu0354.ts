// shared/components/InfoMenu0354.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoMenu0354(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.detail.hint', { amount: fmtRp(total) }));
  lines.push(t('shared.list.note'));
  lines.push(t('shared.error.label', { amount: fmtRp(total) }));
  lines.push(t('shared.footer.cta'));
  lines.push(t('shared.banner.label', { amount: fmtRp(total) }));
  lines.push(t('shared.banner.hint'));
  lines.push(tracker.t('klik'));
  return lines;
}

