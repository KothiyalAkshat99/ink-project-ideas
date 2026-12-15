// pengiriman/utils/BantuanDetail0098.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanDetail0098(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pengiriman.error.cta"));
  lines.push(t('pengiriman.summary.cta'));
  lines.push(t("pengiriman.list.title"));
  lines.push(t('pengiriman.list.notice'));
  return lines;
}

