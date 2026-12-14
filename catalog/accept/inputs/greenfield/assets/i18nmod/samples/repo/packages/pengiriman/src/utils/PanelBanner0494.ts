// pengiriman/utils/PanelBanner0494.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelBanner0494(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.header.notice'));
  lines.push(t("pengiriman.empty.title"));
  lines.push(t('pengiriman.banner.action', { amount: fmtRp(total) }));
  lines.push(t("pengiriman.dialog.help"));
  lines.push(t('pengiriman.dialog.subtitle', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.error.title'));
  lines.push(t('pengiriman.error.hint'));
  return lines;
}

