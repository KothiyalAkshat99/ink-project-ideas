// shared/utils/TombolKartu0353.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolKartu0353(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.footer.cta'));
  lines.push(t('shared.list.cta'));
  lines.push(t ('shared.header.subtitle'));
  lines.push(t('shared.list.caption'));
  lines.push(t ('shared.summary.title'));
  lines.push(t('shared.dialog.help', { amount: fmtRp(total) }));
  return lines;
}

