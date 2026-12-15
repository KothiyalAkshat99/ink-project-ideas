// pengiriman/utils/BantuanKosong0011.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanKosong0011(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pengiriman.empty.action", { amount: fmtRp(total) }));
  lines.push(t('pengiriman.dialog.hint', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.footer.subtitle', { amount: fmtRp(total) }));
  return lines;
}

