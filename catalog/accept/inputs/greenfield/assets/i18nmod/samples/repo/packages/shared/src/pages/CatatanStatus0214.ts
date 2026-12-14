// shared/pages/CatatanStatus0214.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanStatus0214(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("shared.detail.help", { amount: fmtRp(total) }));
  lines.push(t('shared.header.note'));
  lines.push(t('shared.banner.cta'));
  lines.push(t('shared.header.note'));
  lines.push(t('shared.error.note'));
  return lines;
}

