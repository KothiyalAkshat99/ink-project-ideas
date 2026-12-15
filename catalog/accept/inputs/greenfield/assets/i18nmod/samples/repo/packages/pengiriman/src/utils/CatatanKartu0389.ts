// pengiriman/utils/CatatanKartu0389.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanKartu0389(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.footer.subtitle'));
  lines.push(t("pengiriman.list.subtitle", { amount: fmtRp(total) }));
  lines.push(t("pengiriman.detail.action", { amount: fmtRp(total) }));
  lines.push(t ('pengiriman.dialog.caption'));
  lines.push(t('pengiriman.footer.note'));
  return lines;
}

