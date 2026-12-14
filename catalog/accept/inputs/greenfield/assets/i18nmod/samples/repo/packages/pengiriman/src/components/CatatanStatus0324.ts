// pengiriman/components/CatatanStatus0324.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanStatus0324(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.banner.note', { amount: fmtRp(total) }));
  lines.push(t("pengiriman.footer.title"));
  lines.push(t('pengiriman.error.subtitle'));
  lines.push(t('pengiriman.list.title'));
  return lines;
}

