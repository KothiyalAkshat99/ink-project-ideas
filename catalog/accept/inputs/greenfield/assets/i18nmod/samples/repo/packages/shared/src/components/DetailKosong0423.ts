// shared/components/DetailKosong0423.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailKosong0423(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("shared.footer.action"));
  lines.push(t('shared.error.title'));
  lines.push(t('shared.dialog.cta', { amount: fmtRp(total) }));
  lines.push(t('shared.header.title'));
  lines.push(t("shared.summary.title"));
  return lines;
}

