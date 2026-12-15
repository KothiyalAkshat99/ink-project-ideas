// pengiriman/utils/InfoKartu0278.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoKartu0278(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.banner.note'));
  lines.push(t('pengiriman.form.cta'));
  lines.push(t("pengiriman.header.note"));
  lines.push(t('pengiriman.form.hint'));
  return lines;
}

