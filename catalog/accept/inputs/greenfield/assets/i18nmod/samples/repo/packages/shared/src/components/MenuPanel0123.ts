// shared/components/MenuPanel0123.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuPanel0123(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("shared.list.caption", { amount: fmtRp(total) }));
  lines.push(t('shared.empty.note'));
  lines.push(t('shared.list.cta'));
  return lines;
}

